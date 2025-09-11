#!/usr/bin/env python3
"""
Smart Attendance Pi Scanner
==========================
Complete Raspberry Pi scanner with WiFi, Bluetooth, and network detection
Follows hybrid verification priority: WiFi MAC → Bluetooth → RFID

Features:
- WiFi device scanning with iwlist
- Bluetooth device scanning with hcitool
- Network device scanning with nmap
- Real-time backend integration
- Device name resolution
- Configurable scan intervals
- Error handling and retry logic
"""

import subprocess
import requests
import time
import json
import re
import logging
from datetime import datetime
from typing import List, Dict, Optional
import socket
import threading

# Configuration
BACKEND_URL = "http://100.104.166.12:8000"  # Tailscale Mac IP
# BACKEND_URL = "http://192.168.1.100:8000"  # Local network fallback
API_KEY = "pi_scanner_001"
DEVICE_ID = "raspberrypi_classroom_1"
CLASSROOM_ID = "CS101"

# Target devices to specifically detect (Himanshu's devices)
TARGET_DEVICES = {
    "60:ff:9e:3c:dd:28": {
        "name": "Himanshu's Laptop",
        "student": "dandekarhimanshu2006@gmail.com",
        "type": "laptop"
    },
    "60:ff:9e:3c:dd:29": {
        "name": "Himanshu's Laptop Bluetooth",
        "student": "dandekarhimanshu2006@gmail.com", 
        "type": "bluetooth"
    }
}

# Scan configuration
SCAN_INTERVAL = 20  # seconds (reduced for better real-time response)
WIFI_INTERFACE = "wlan0"
BLUETOOTH_INTERFACE = "hci0"
MAX_SCAN_TIMEOUT = 15  # seconds per scan type

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/pi_scanner.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SmartPiScanner:
    def __init__(self):
        self.last_scan_time = None
        self.detected_devices = set()
        self.scan_count = 0
        
    def run_command(self, command: str, timeout: int = 30) -> Optional[str]:
        """Run a shell command with timeout and error handling"""
        try:
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True, 
                timeout=timeout
            )
            if result.returncode == 0:
                return result.stdout
            else:
                logger.warning(f"Command failed: {command} - {result.stderr}")
                return None
        except subprocess.TimeoutExpired:
            logger.error(f"Command timeout: {command}")
            return None
        except Exception as e:
            logger.error(f"Command error: {command} - {str(e)}")
            return None

    def scan_wifi_devices(self) -> List[Dict]:
        """Scan for WiFi devices using iwlist"""
        logger.info("🔍 Scanning WiFi devices...")
        devices = []
        
        try:
            # Scan for networks and connected devices
            wifi_output = self.run_command(f"sudo iwlist {WIFI_INTERFACE} scan")
            if not wifi_output:
                logger.warning("No WiFi scan output")
                return devices
            
            # Parse WiFi scan results
            current_device = {}
            for line in wifi_output.split('\n'):
                line = line.strip()
                
                if "Cell" in line and "Address:" in line:
                    if current_device:
                        devices.append(current_device)
                    
                    # Extract MAC address
                    mac_match = re.search(r'Address:\s*([a-fA-F0-9:]{17})', line)
                    if mac_match:
                        current_device = {
                            "mac": mac_match.group(1).lower(),
                            "type": "wifi",
                            "signal": None,
                            "ssid": None
                        }
                
                elif "ESSID:" in line and current_device:
                    ssid_match = re.search(r'ESSID:"([^"]*)"', line)
                    if ssid_match:
                        current_device["ssid"] = ssid_match.group(1)
                
                elif "Signal level=" in line and current_device:
                    signal_match = re.search(r'Signal level=(-?\d+)', line)
                    if signal_match:
                        current_device["signal"] = int(signal_match.group(1))
            
            if current_device:
                devices.append(current_device)
            
            # Also try to get ARP table for local network devices
            arp_output = self.run_command("arp -a")
            if arp_output:
                for line in arp_output.split('\n'):
                    # Parse ARP entries: hostname (ip) at mac [ether] on interface
                    arp_match = re.search(r'\(([0-9.]+)\) at ([a-fA-F0-9:]{17})', line)
                    if arp_match:
                        ip, mac = arp_match.groups()
                        mac = mac.lower()
                        
                        # Check if this MAC is not already in our WiFi scan
                        if not any(d["mac"] == mac for d in devices):
                            devices.append({
                                "mac": mac,
                                "type": "network",
                                "ip": ip,
                                "signal": None,
                                "ssid": None
                            })
            
            logger.info(f"✅ Found {len(devices)} WiFi/Network devices")
            
            # Log target devices found
            for device in devices:
                if device["mac"] in TARGET_DEVICES:
                    target_info = TARGET_DEVICES[device["mac"]]
                    logger.info(f"🎯 TARGET DETECTED: {target_info['name']} ({device['mac']})")
            
            return devices
            
        except Exception as e:
            logger.error(f"WiFi scan error: {str(e)}")
            return devices

    def scan_bluetooth_devices(self) -> List[Dict]:
        """Scan for Bluetooth devices using hcitool"""
        logger.info("🔵 Scanning Bluetooth devices...")
        devices = []
        
        try:
            # Enable Bluetooth scanning
            self.run_command(f"sudo hciconfig {BLUETOOTH_INTERFACE} up")
            self.run_command(f"sudo hciconfig {BLUETOOTH_INTERFACE} piscan")
            
            # Scan for discoverable devices
            bt_output = self.run_command("sudo hcitool scan", timeout=20)
            if bt_output:
                for line in bt_output.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('Scanning'):
                        # Parse format: "MAC_ADDRESS    Device_Name"
                        parts = line.split('\t')
                        if len(parts) >= 2:
                            mac = parts[0].strip().lower()
                            name = parts[1].strip()
                            
                            devices.append({
                                "mac": mac,
                                "name": name,
                                "type": "bluetooth",
                                "rssi": None
                            })
            
            # Also scan for devices in range (with RSSI)
            lescan_output = self.run_command("sudo timeout 10 hcitool lescan", timeout=15)
            if lescan_output:
                for line in lescan_output.split('\n'):
                    if line.strip() and ':' in line:
                        parts = line.strip().split()
                        if len(parts) >= 2:
                            mac = parts[0].lower()
                            name = ' '.join(parts[1:]) if len(parts) > 1 else "Unknown"
                            
                            # Add if not already found
                            if not any(d["mac"] == mac for d in devices):
                                devices.append({
                                    "mac": mac,
                                    "name": name,
                                    "type": "bluetooth_le",
                                    "rssi": None
                                })
            
            logger.info(f"✅ Found {len(devices)} Bluetooth devices")
            
            # Log target devices found
            for device in devices:
                if device["mac"] in TARGET_DEVICES:
                    target_info = TARGET_DEVICES[device["mac"]]
                    logger.info(f"🎯 TARGET DETECTED: {target_info['name']} ({device['mac']})")
            
            return devices
            
        except Exception as e:
            logger.error(f"Bluetooth scan error: {str(e)}")
            return devices

    def scan_network_devices(self) -> List[Dict]:
        """Scan local network for active devices using nmap"""
        logger.info("🌐 Scanning network devices...")
        devices = []
        
        try:
            # Get local network range
            ip_output = self.run_command("hostname -I")
            if not ip_output:
                return devices
            
            local_ip = ip_output.strip().split()[0]
            network_range = '.'.join(local_ip.split('.')[:-1]) + '.0/24'
            
            logger.info(f"Scanning network range: {network_range}")
            
            # Quick ping scan
            nmap_output = self.run_command(f"nmap -sn {network_range}", timeout=30)
            if nmap_output:
                current_ip = None
                for line in nmap_output.split('\n'):
                    if "Nmap scan report for" in line:
                        ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                        if ip_match:
                            current_ip = ip_match.group(1)
                    
                    elif "MAC Address:" in line and current_ip:
                        mac_match = re.search(r'MAC Address:\s*([a-fA-F0-9:]{17})', line)
                        if mac_match:
                            mac = mac_match.group(1).lower()
                            devices.append({
                                "ip": current_ip,
                                "mac": mac,
                                "type": "network",
                                "hostname": None
                            })
                            current_ip = None
            
            logger.info(f"✅ Found {len(devices)} network devices")
            
            # Log target devices found
            for device in devices:
                if device["mac"] in TARGET_DEVICES:
                    target_info = TARGET_DEVICES[device["mac"]]
                    logger.info(f"🎯 TARGET DETECTED: {target_info['name']} ({device['mac']})")
            
            return devices
            
        except Exception as e:
            logger.error(f"Network scan error: {str(e)}")
            return devices

    def send_attendance_to_backend(self, wifi_devices: List[Dict], 
                                 bluetooth_devices: List[Dict], 
                                 network_devices: List[Dict]) -> bool:
        """Send detected devices to backend for attendance processing"""
        try:
            # Prepare MAC addresses and Bluetooth IDs
            mac_addresses = []
            bluetooth_ids = []
            device_details = {}
            
            # Process WiFi devices
            for device in wifi_devices:
                mac = device["mac"]
                mac_addresses.append(mac)
                device_details[mac] = {
                    "type": "wifi",
                    "ssid": device.get("ssid"),
                    "signal": device.get("signal"),
                    "name": TARGET_DEVICES.get(mac, {}).get("name", "Unknown Device")
                }
            
            # Process network devices
            for device in network_devices:
                mac = device["mac"]
                if mac not in mac_addresses:  # Avoid duplicates
                    mac_addresses.append(mac)
                    device_details[mac] = {
                        "type": "network",
                        "ip": device.get("ip"),
                        "hostname": device.get("hostname"),
                        "name": TARGET_DEVICES.get(mac, {}).get("name", "Unknown Device")
                    }
            
            # Process Bluetooth devices
            for device in bluetooth_devices:
                mac = device["mac"]
                bluetooth_ids.append(mac)
                device_details[mac] = {
                    "type": "bluetooth",
                    "name": device.get("name", "Unknown Device"),
                    "rssi": device.get("rssi")
                }
            
            # Prepare payload
            payload = {
                "device_id": DEVICE_ID,
                "classroom_id": CLASSROOM_ID,
                "mac_addresses": mac_addresses,
                "bluetooth_ids": bluetooth_ids,
                "rfid_tag": None,  # Can be added later for RFID integration
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "api_key": API_KEY,
                "device_details": device_details
            }
            
            logger.info(f"📤 Sending to backend: {len(mac_addresses)} MAC addresses, {len(bluetooth_ids)} Bluetooth IDs")
            
            # Send to backend
            response = requests.post(
                f"{BACKEND_URL}/api/attendance",
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"✅ Backend response: {result.get('message', 'Success')}")
                
                if "students_detected" in result:
                    detected_students = result["students_detected"]
                    if detected_students:
                        logger.info(f"🎓 Students detected: {detected_students}")
                    else:
                        logger.info("🔍 No registered students detected in this scan")
                
                return True
            else:
                logger.error(f"❌ Backend error: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Network error sending to backend: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"❌ Error sending to backend: {str(e)}")
            return False

    def perform_scan_cycle(self):
        """Perform one complete scan cycle"""
        self.scan_count += 1
        logger.info(f"\n🔄 Starting scan cycle #{self.scan_count}")
        logger.info("=" * 50)
        
        start_time = time.time()
        
        # Perform scans in parallel (using threading for better performance)
        wifi_devices = []
        bluetooth_devices = []
        network_devices = []
        
        def wifi_scan():
            nonlocal wifi_devices
            wifi_devices = self.scan_wifi_devices()
        
        def bluetooth_scan():
            nonlocal bluetooth_devices
            bluetooth_devices = self.scan_bluetooth_devices()
        
        def network_scan():
            nonlocal network_devices
            network_devices = self.scan_network_devices()
        
        # Start scans
        threads = [
            threading.Thread(target=wifi_scan),
            threading.Thread(target=bluetooth_scan),
            threading.Thread(target=network_scan)
        ]
        
        for thread in threads:
            thread.start()
        
        for thread in threads:
            thread.join()
        
        scan_duration = time.time() - start_time
        
        # Log scan results
        total_devices = len(wifi_devices) + len(bluetooth_devices) + len(network_devices)
        logger.info(f"📊 Scan complete in {scan_duration:.1f}s - {total_devices} devices found")
        
        # Check for target devices
        all_macs = [d["mac"] for d in wifi_devices + bluetooth_devices + network_devices]
        target_found = [mac for mac in all_macs if mac in TARGET_DEVICES]
        
        if target_found:
            logger.info(f"🎯 TARGET DEVICES FOUND: {target_found}")
            for mac in target_found:
                target = TARGET_DEVICES[mac]
                logger.info(f"   • {target['name']} ({target['student']})")
        else:
            logger.info("🔍 No target devices detected in this scan")
        
        # Send to backend with retry logic
        success = False
        for attempt in range(3):  # Retry up to 3 times
            success = self.send_attendance_to_backend(wifi_devices, bluetooth_devices, network_devices)
            if success:
                break
            else:
                logger.warning(f"Attempt {attempt + 1} failed, retrying...")
                time.sleep(2)
        
        if success:
            logger.info("✅ Scan cycle completed successfully")
        else:
            logger.warning("⚠️ Scan cycle completed with backend errors")
        
        self.last_scan_time = datetime.utcnow()

    def run(self):
        """Main scanner loop"""
        logger.info("🍓 Smart Attendance Pi Scanner Starting...")
        logger.info(f"Backend URL: {BACKEND_URL}")
        logger.info(f"Device ID: {DEVICE_ID}")
        logger.info(f"Classroom: {CLASSROOM_ID}")
        logger.info(f"Scan Interval: {SCAN_INTERVAL}s")
        logger.info(f"Target Devices: {len(TARGET_DEVICES)}")
        
        for mac, info in TARGET_DEVICES.items():
            logger.info(f"  • {info['name']} ({mac}) - {info['student']}")
        
        logger.info("=" * 50)
        
        try:
            while True:
                try:
                    self.perform_scan_cycle()
                    
                    logger.info(f"⏳ Waiting {SCAN_INTERVAL}s for next scan...")
                    time.sleep(SCAN_INTERVAL)
                    
                except KeyboardInterrupt:
                    logger.info("\n🛑 Scanner stopped by user")
                    break
                except Exception as e:
                    logger.error(f"❌ Error in scan cycle: {str(e)}")
                    logger.info(f"⏳ Waiting {SCAN_INTERVAL}s before retry...")
                    time.sleep(SCAN_INTERVAL)
                    
        except KeyboardInterrupt:
            logger.info("🛑 Scanner shutting down...")
        
        logger.info("✅ Smart Attendance Pi Scanner stopped")

def test_backend_connection():
    """Test connection to backend server"""
    try:
        response = requests.get(f"{BACKEND_URL}/users", timeout=5)
        if response.status_code == 200:
            logger.info("✅ Backend connection successful")
            return True
        else:
            logger.error(f"❌ Backend returned {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ Cannot connect to backend: {str(e)}")
        return False

if __name__ == "__main__":
    print("🍓 Smart Attendance Pi Scanner")
    print("=" * 40)
    
    # Test backend connection first
    if not test_backend_connection():
        print(f"❌ Cannot connect to backend at {BACKEND_URL}")
        print("Please check:")
        print("1. Backend server is running")
        print("2. Network connectivity")
        print("3. Firewall settings")
        exit(1)
    
    # Start scanner
    scanner = SmartPiScanner()
    scanner.run()