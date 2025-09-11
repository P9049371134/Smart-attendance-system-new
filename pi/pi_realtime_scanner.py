#!/usr/bin/env python3
"""
Real-time WiFi and Bluetooth Scanner for Raspberry Pi
This runs on the actual Raspberry Pi and scans for devices in the environment
"""

import time
import requests
import subprocess
import re
import json
import os
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration - UPDATE THESE FOR YOUR SETUP
BACKEND_URL = "http://100.x.x.x:8000"  # Update with your Mac's Tailscale IP (run: tailscale ip -4 on Mac)
# Alternative: Use local network IP if not using Tailscale
# BACKEND_URL = "http://192.168.1.x:8000"  # Update with your Mac's local IP
DEVICE_ID = "PI_CLASSROOM_01"
CLASSROOM_ID = "ROOM_A_101"
API_KEY = "your_device_api_key_here"  # Get from admin dashboard
SCAN_INTERVAL = 15  # seconds between scans
WIFI_INTERFACE = "wlan0"  # WiFi interface name on Pi

class RaspberryPiScanner:
    def __init__(self):
        self.device_names = {}  # Cache for device names
        self.check_requirements()
        
    def check_requirements(self):
        """Check if required tools are available on Pi"""
        logger.info("🔍 Checking Raspberry Pi requirements...")
        
        # Check if running on Pi
        try:
            with open('/proc/cpuinfo', 'r') as f:
                cpuinfo = f.read()
                if 'Raspberry Pi' not in cpuinfo and 'BCM' not in cpuinfo:
                    logger.warning("⚠️  This doesn't appear to be a Raspberry Pi")
        except:
            pass
            
        # Check required commands
        commands = ['iwlist', 'hcitool', 'arp']
        for cmd in commands:
            if subprocess.call(['which', cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) != 0:
                logger.warning(f"⚠️  Command '{cmd}' not found. Install with: sudo apt install {cmd}")
        
        logger.info("✅ Requirement check complete")
    
    def scan_wifi_devices_pi(self):
        """Scan for WiFi devices on Raspberry Pi using iwlist"""
        try:
            # Run iwlist scan to get nearby devices
            result = subprocess.run(
                ['sudo', 'iwlist', WIFI_INTERFACE, 'scan'],
                capture_output=True,
                text=True,
                timeout=20
            )
            
            if result.returncode != 0:
                logger.error(f"❌ WiFi scan failed: {result.stderr}")
                return [], []
            
            mac_addresses = []
            device_info = []
            
            lines = result.stdout.split('\n')
            current_cell = {}
            
            for line in lines:
                line = line.strip()
                
                # New cell (access point)
                if line.startswith('Cell ') and 'Address:' in line:
                    # Process previous cell
                    if current_cell.get('mac'):
                        mac_addresses.append(current_cell['mac'])
                        device_info.append(current_cell)
                    
                    # Start new cell
                    mac_match = re.search(r'([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})', line)
                    if mac_match:
                        current_cell = {
                            'mac': mac_match.group().lower().replace('-', ':'),
                            'name': 'Unknown Network',
                            'type': 'WiFi Access Point',
                            'signal': 'Unknown'
                        }
                
                # Extract SSID
                elif line.startswith('ESSID:') and current_cell:
                    ssid = line.split('ESSID:')[1].strip().strip('\"')
                    if ssid and ssid != '<hidden>':
                        current_cell['name'] = ssid
                
                # Extract signal strength
                elif 'Signal level=' in line and current_cell:
                    signal_match = re.search(r'Signal level=([^\\s]+)', line)
                    if signal_match:
                        current_cell['signal'] = signal_match.group(1)
            
            # Process last cell
            if current_cell.get('mac'):
                mac_addresses.append(current_cell['mac'])
                device_info.append(current_cell)
            
            # Filter valid MACs and cache names
            valid_macs = []
            valid_info = []
            for i, mac in enumerate(mac_addresses):
                if self.is_valid_mac(mac):
                    valid_macs.append(mac)
                    valid_info.append(device_info[i])
                    self.device_names[mac] = device_info[i]['name']
            
            return valid_macs, valid_info
            
        except subprocess.TimeoutExpired:
            logger.warning("⚠️  WiFi scan timeout")
            return [], []
        except Exception as e:
            logger.error(f"❌ WiFi scan error: {e}")
            return [], []
    
    def scan_bluetooth_devices_pi(self):
        """Scan for Bluetooth devices on Raspberry Pi using hcitool"""
        try:
            # First, make sure Bluetooth is up
            subprocess.run(['sudo', 'hciconfig', 'hci0', 'up'], 
                         capture_output=True, timeout=5)
            
            # Run hcitool scan to find nearby Bluetooth devices
            result = subprocess.run(
                ['sudo', 'hcitool', 'scan', '--length=8'],
                capture_output=True,
                text=True,
                timeout=25
            )
            
            bluetooth_devices = []
            device_info = []
            
            if result.returncode != 0:
                logger.warning(f"⚠️  Bluetooth scan warning: {result.stderr}")
                # Try lescan for BLE devices
                return self.scan_bluetooth_le_pi()
            
            lines = result.stdout.split('\n')
            for line in lines:
                line = line.strip()
                if line and ':' in line and len(line) > 17:
                    # Parse line: "AA:BB:CC:DD:EE:FF    Device Name"
                    parts = line.split(None, 1)
                    if len(parts) >= 1:
                        bt_mac = parts[0].strip()
                        bt_name = parts[1].strip() if len(parts) > 1 else f"Device-{bt_mac[-5:].replace(':', '')}"
                        
                        if self.is_valid_mac(bt_mac):
                            bt_id = f"{bt_name}_{bt_mac.lower()}"
                            bluetooth_devices.append(bt_id)
                            device_info.append({
                                'id': bt_id,
                                'name': bt_name,
                                'address': bt_mac.lower(),
                                'type': 'Bluetooth Classic'
                            })
                            self.device_names[bt_mac.lower()] = bt_name
            
            return bluetooth_devices, device_info
            
        except subprocess.TimeoutExpired:
            logger.warning("⚠️  Bluetooth scan timeout")
            return [], []
        except Exception as e:
            logger.error(f"❌ Bluetooth scan error: {e}")
            return [], []
    
    def scan_bluetooth_le_pi(self):
        """Scan for Bluetooth Low Energy devices"""
        try:
            # Use hcitool lescan for BLE devices
            process = subprocess.Popen(
                ['sudo', 'hcitool', 'lescan'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            bluetooth_devices = []
            device_info = []
            
            # Let it scan for 10 seconds
            time.sleep(10)
            process.terminate()
            
            try:
                stdout, stderr = process.communicate(timeout=2)
                
                lines = stdout.split('\n')
                for line in lines:
                    line = line.strip()
                    if line and ':' in line and len(line) > 17:
                        parts = line.split(None, 1)
                        if len(parts) >= 1:
                            bt_mac = parts[0].strip()
                            bt_name = parts[1].strip() if len(parts) > 1 else f"BLE-{bt_mac[-5:].replace(':', '')}"
                            
                            if self.is_valid_mac(bt_mac):
                                bt_id = f"{bt_name}_{bt_mac.lower()}"
                                bluetooth_devices.append(bt_id)
                                device_info.append({
                                    'id': bt_id,
                                    'name': bt_name,
                                    'address': bt_mac.lower(),
                                    'type': 'Bluetooth LE'
                                })
            
            except subprocess.TimeoutExpired:
                process.kill()
            
            return bluetooth_devices, device_info
            
        except Exception as e:
            logger.error(f"❌ Bluetooth LE scan error: {e}")
            return [], []
    
    def scan_network_devices_pi(self):
        """Scan for devices on local network using ARP table and nmap"""
        try:
            # Get ARP table
            result = subprocess.run(['arp', '-a'], capture_output=True, text=True, timeout=5)
            
            mac_addresses = []
            device_info = []
            
            lines = result.stdout.split('\n')
            for line in lines:
                # Parse ARP entries: hostname (ip) at mac on interface
                match = re.search(r'(\S+)\s+\(([^)]+)\)\s+at\s+([0-9a-fA-F:]{17})', line)
                if match:
                    hostname = match.group(1)
                    ip = match.group(2)
                    mac = match.group(3).lower()
                    
                    if self.is_valid_mac(mac):
                        mac_addresses.append(mac)
                        device_name = hostname if hostname != '?' else f"Device-{ip.split('.')[-1]}"
                        device_info.append({
                            'mac': mac,
                            'name': device_name,
                            'ip': ip,
                            'type': 'Network Device',
                            'manufacturer': self.get_device_manufacturer(mac)
                        })
                        self.device_names[mac] = device_name
            
            return mac_addresses, device_info
            
        except Exception as e:
            logger.error(f"❌ Network scan error: {e}")
            return [], []
    
    def is_valid_mac(self, mac):
        """Check if MAC address format is valid"""
        if not mac or len(mac) != 17:
            return False
        
        parts = mac.split(':')
        if len(parts) != 6:
            return False
            
        for part in parts:
            if len(part) != 2:
                return False
            try:
                int(part, 16)
            except ValueError:
                return False
        
        return True
    
    def get_device_manufacturer(self, mac):
        """Get device manufacturer from MAC address (first 3 octets)"""
        if not mac:
            return "Unknown"
            
        oui = mac[:8].replace(':', '').upper()
        
        # Common OUI mappings
        oui_map = {
            "F81A67": "Apple", 
            "B08597": "Apple",
            "3C0754": "Apple",
            "A4B197": "Apple",
            "40A36B": "Apple",
            "E0B9BA": "Apple",
            "EC016B": "Apple",
            "28CFE9": "Apple",
            "7CD1C3": "Apple",
            "BC926B": "Apple",
            "10417F": "Samsung",
            "002454": "Samsung",
            "00137F": "Samsung",
            "0007AB": "Samsung",
            "889FFD": "Samsung",
            "38892C": "Samsung",
            "E432CB": "Samsung",
            "1C666D": "Samsung",
            "187E3D": "Samsung",
            "60FF9E": "Himanshu Device",  # Add Himanshu's OUI
        }
        
        return oui_map.get(oui[:6], f"Unknown-{oui[:6]}")
    
    def send_attendance_data(self, mac_addresses, bluetooth_ids, device_details=None):
        """Send attendance data to backend with device details"""
        payload = {
            "device_id": DEVICE_ID,
            "classroom_id": CLASSROOM_ID,
            "mac_addresses": mac_addresses,
            "bluetooth_ids": bluetooth_ids,
            "rfid_tag": None,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "api_key": API_KEY,
            "device_details": device_details or {}
        }
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/attendance",
                json=payload,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ Pi attendance data sent successfully!")
                logger.info(f"   Students detected: {len(data.get('students_detected', []))}")
                if data.get('students_detected'):
                    logger.info(f"   Student IDs: {data['students_detected']}")
                    # Check if Himanshu was detected
                    for student_id in data['students_detected']:
                        if student_id == 7:  # Himanshu's ID
                            logger.info(f"   🎯 HIMANSHU DETECTED! Student ID: {student_id}")
                return True
            else:
                logger.error(f"❌ Server error: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Network error: {e}")
            logger.error(f"   Check if backend is running at: {BACKEND_URL}")
            return False
        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            return False
    
    def start_pi_scanning(self):
        """Start real-time scanning on Raspberry Pi"""
        logger.info("🍓 Raspberry Pi Real-Time Attendance Scanner Started")
        logger.info(f"   Device ID: {DEVICE_ID}")
        logger.info(f"   Classroom: {CLASSROOM_ID}")
        logger.info(f"   Backend: {BACKEND_URL}")
        logger.info(f"   WiFi Interface: {WIFI_INTERFACE}")
        logger.info("   Scanning for REAL WiFi + Bluetooth + Network devices...")
        logger.info("   Press Ctrl+C to stop.\n")
        
        # Check if configuration needs updating
        if "100.x.x.x" in BACKEND_URL or "192.168.1.x" in BACKEND_URL:
            logger.error("❌ Please update BACKEND_URL with your Mac's actual IP address")
            logger.error("   Get Tailscale IP: Run 'tailscale ip -4' on your Mac")
            logger.error("   Get Local IP: Run 'ifconfig' on your Mac and look for 192.168.x.x")
            return
        
        if API_KEY == "your_device_api_key_here":
            logger.warning("⚠️  Please update API_KEY from admin dashboard")
        
        scan_count = 0
        
        try:
            while True:
                scan_count += 1
                logger.info(f"📡 Pi Scan #{scan_count} - {datetime.now().strftime('%H:%M:%S')}")
                
                # Perform all scans on Pi
                wifi_macs, wifi_info = self.scan_wifi_devices_pi()
                bluetooth_ids, bluetooth_info = self.scan_bluetooth_devices_pi()
                network_macs, network_info = self.scan_network_devices_pi()
                
                # Combine all MAC addresses (remove duplicates)
                all_macs = list(set(wifi_macs + network_macs))
                
                # Combine device information
                all_device_info = wifi_info + bluetooth_info + network_info
                
                # Create device details mapping
                device_details = {}
                for info in all_device_info:
                    if 'mac' in info:
                        device_details[info['mac']] = {
                            'name': info['name'],
                            'type': info['type'],
                            'manufacturer': info.get('manufacturer', self.get_device_manufacturer(info['mac']))
                        }
                    if 'id' in info:
                        device_details[info['id']] = {
                            'name': info['name'],
                            'type': info['type'],
                            'address': info.get('address', '')
                        }
                
                # Log results with device names
                logger.info(f"   📶 WiFi Networks: {len(wifi_macs)}")
                for i, mac in enumerate(wifi_macs[:3]):
                    name = self.device_names.get(mac, "Unknown")
                    logger.info(f"     {i+1}. {name} - {mac}")
                
                logger.info(f"   📱 Bluetooth Devices: {len(bluetooth_ids)}")
                for i, bt_id in enumerate(bluetooth_ids[:3]):
                    logger.info(f"     {i+1}. {bt_id}")
                
                logger.info(f"   🌐 Network Devices: {len(network_macs)}")
                for i, mac in enumerate(network_macs[:3]):
                    name = self.device_names.get(mac, "Unknown")
                    manufacturer = self.get_device_manufacturer(mac)
                    logger.info(f"     {i+1}. {name} ({manufacturer}) - {mac}")
                    
                    # Highlight if Himanshu's device is detected
                    if mac.startswith("60:ff:9e"):
                        logger.info(f"     🎯 POSSIBLE HIMANSHU DEVICE DETECTED: {mac}")
                
                logger.info(f"   📊 Total Unique MACs: {len(all_macs)}")
                
                # Send to backend
                success = self.send_attendance_data(all_macs, bluetooth_ids, device_details)
                
                if not success:
                    logger.warning("⚠️  Failed to send data, will retry next scan")
                
                logger.info("")
                time.sleep(SCAN_INTERVAL)
                
        except KeyboardInterrupt:
            logger.info("\n🛑 Pi scanning stopped by user")
        except Exception as e:
            logger.error(f"❌ Fatal error: {e}")
        finally:
            logger.info("👋 Pi scanner stopped!")

def main():
    """Main function"""
    # Check if running as root (required for WiFi/Bluetooth scanning)
    if os.geteuid() != 0:
        logger.error("❌ This script must be run as root (use sudo)")
        logger.error("   Run: sudo python3 pi_realtime_scanner.py")
        return
    
    print("🍓 Starting Raspberry Pi Real-Time Scanner...")
    print("This will scan for actual devices using Pi's WiFi and Bluetooth")
    print("Make sure your Pi is connected to the same network as your Mac.\n")
    
    scanner = RaspberryPiScanner()
    scanner.start_pi_scanning()

if __name__ == "__main__":
    main()