#!/usr/bin/env python3
"""
Real-time WiFi and Bluetooth Scanner for Raspberry Pi
Configured for Himanshu's setup with Tailscale networking
"""

import time
import requests
import subprocess
import re
import json
import os
from datetime import datetime
import logging
import sys

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration - CONFIGURED FOR YOUR SETUP
BACKEND_URL = "http://100.104.166.12:8000"  # Your Mac's Tailscale IP
DEVICE_ID = "PI_HIMANSHU_CLASSROOM_01"
CLASSROOM_ID = "ROOM_A_101"
API_KEY = "demo_key_for_testing"  # Will work for demo
SCAN_INTERVAL = 15  # seconds between scans
WIFI_INTERFACE = "wlan0"  # WiFi interface name on Pi

class RaspberryPiScanner:
    def __init__(self):
        self.device_names = {}  # Cache for device names
        self.check_requirements()
        self.session = requests.Session()  # Reuse HTTP connection for better performance
        self.session.timeout = 15
        
    def check_requirements(self):
        """Check if required tools are available on Pi"""
        logger.info("🔍 Checking Raspberry Pi requirements...")
        
        # Check required commands
        commands = ['iwlist', 'hcitool', 'arp']
        for cmd in commands:
            if subprocess.call(['which', cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) != 0:
                logger.warning(f"⚠️  Command '{cmd}' not found. Install with: sudo apt install {cmd}")
        
        logger.info("✅ Requirement check complete")
    
    def scan_network_devices_pi(self):
        """Scan for devices on local network using ARP table"""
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
        
        # Common OUI mappings - including Himanshu's device
        oui_map = {
            "60FF9E": "🎯 HIMANSHU'S DEVICE",  # Your specific device MAC prefix
            "F81A67": "Apple", 
            "B08597": "Apple",
            "10417F": "Samsung",
            "002454": "Samsung",
        }
        
        return oui_map.get(oui[:6], f"Unknown-{oui[:6]}")
    
    def send_attendance_data(self, mac_addresses, bluetooth_ids, device_details=None):
        """Send attendance data to backend with device details"""
        payload = {
            "device_id": DEVICE_ID,
            "classroom_id": CLASSROOM_ID,
            "mac_addresses": mac_addresses,
            "bluetooth_ids": bluetooth_ids or [],
            "rfid_tag": None,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "api_key": API_KEY,
            "device_details": device_details or {}
        }
        
        try:
            response = self.session.post(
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
                        if student_id == 2:  # Himanshu's ID based on your email
                            logger.info(f"   🎯 🎉 HIMANSHU DETECTED! Student ID: {student_id}")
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
        logger.info("   🎯 Looking for Himanshu's device: 60:ff:9e:3c:dd:28")
        logger.info("   Press Ctrl+C to stop.\n")
        
        scan_count = 0
        
        try:
            while True:
                scan_count += 1
                logger.info(f"📡 Pi Scan #{scan_count} - {datetime.now().strftime('%H:%M:%S')}")
                
                # Perform network scan (most reliable for Himanshu's device)
                network_macs, network_info = self.scan_network_devices_pi()
                
                # Create device details mapping
                device_details = {}
                for info in network_info:
                    if 'mac' in info:
                        device_details[info['mac']] = {
                            'name': info['name'],
                            'type': info['type'],
                            'manufacturer': info.get('manufacturer', self.get_device_manufacturer(info['mac']))
                        }
                
                # Log results with device names
                logger.info(f"   🌐 Network Devices: {len(network_macs)}")
                for i, mac in enumerate(network_macs):
                    name = self.device_names.get(mac, "Unknown")
                    manufacturer = self.get_device_manufacturer(mac)
                    logger.info(f"     {i+1}. {name} ({manufacturer}) - {mac}")
                    
                    # Highlight if Himanshu's device is detected
                    if mac.startswith("60:ff:9e"):
                        logger.info(f"     🎯 🎉 HIMANSHU'S DEVICE DETECTED: {mac}")
                
                logger.info(f"   📊 Total MACs: {len(network_macs)}")
                
                # Send to backend
                success = self.send_attendance_data(network_macs, [], device_details)
                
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
    
    def start_pi_scanning_test(self):
        """Start a single scan cycle for testing"""
        logger.info("📡 Pi Test Scan - %s", datetime.now().strftime('%H:%M:%S'))
        
        # Perform network scan (most reliable for Himanshu's device)
        network_macs, network_info = self.scan_network_devices_pi()
        
        # Create device details mapping
        device_details = {}
        for info in network_info:
            if 'mac' in info:
                device_details[info['mac']] = {
                    'name': info['name'],
                    'type': info['type'],
                    'manufacturer': info.get('manufacturer', self.get_device_manufacturer(info['mac']))
                }
        
        # Log results with device names
        logger.info(f"   🌐 Network Devices: {len(network_macs)}")
        for i, mac in enumerate(network_macs):
            name = self.device_names.get(mac, "Unknown")
            manufacturer = self.get_device_manufacturer(mac)
            logger.info(f"     {i+1}. {name} ({manufacturer}) - {mac}")
            
            # Highlight if Himanshu's device is detected
            if mac.startswith("60:ff:9e"):
                logger.info(f"     🎯 🎉 HIMANSHU'S DEVICE DETECTED: {mac}")
        
        logger.info(f"   📊 Total MACs: {len(network_macs)}")
        
        # Send to backend
        success = self.send_attendance_data(network_macs, [], device_details)
        
        if not success:
            logger.warning("⚠️  Failed to send data")
        else:
            logger.info("✅ Test scan completed successfully")

def main():
    """Main function"""    
    print("🍓 Starting Raspberry Pi Real-Time Scanner...")
    print("🎯 Specifically configured for Himanshu's device detection")
    print("   Looking for MAC: 60:ff:9e:3c:dd:28")
    print("   Backend: http://100.104.166.12:8000")
    print("")
    
    # Check if we should run for a limited time (for testing)
    max_scans = 3
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        max_scans = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    
    scanner = RaspberryPiScanner()
    
    # Run for a limited number of scans if in test mode
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        for i in range(max_scans):
            try:
                scanner.start_pi_scanning_test()
                if i < max_scans - 1:  # Don't sleep after the last scan
                    time.sleep(15)  # Wait between scans
            except KeyboardInterrupt:
                print("\n🛑 Pi scanning stopped by user")
                break
    else:
        scanner.start_pi_scanning()

if __name__ == "__main__":
    main()