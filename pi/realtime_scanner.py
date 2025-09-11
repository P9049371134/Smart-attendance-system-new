#!/usr/bin/env python3
"""
Real-time WiFi and Bluetooth Scanner for Smart Attendance System
This scans for actual devices in your environment (not demo data)
"""

import time
import requests
import subprocess
import re
import json
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration
BACKEND_URL = "http://127.0.0.1:8000"  # Update with your server URL
DEVICE_ID = "PI_CLASSROOM_01"
CLASSROOM_ID = "ROOM_A_101"
API_KEY = "your_device_api_key_here"
SCAN_INTERVAL = 12  # seconds between scans

class RealTimeScanner:
    def __init__(self):
        self.device_names = {}  # Cache for device names
        
    def scan_wifi_devices_macos(self):
        """Scan for WiFi devices on macOS using airport utility"""
        try:
            # Use airport utility to scan for WiFi networks
            result = subprocess.run([
                '/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport',
                '-s'
            ], capture_output=True, text=True, timeout=15)
            
            mac_addresses = []
            device_info = []
            
            lines = result.stdout.split('\n')
            for line in lines[1:]:  # Skip header
                if line.strip():
                    # Parse WiFi scan results
                    parts = line.split()
                    if len(parts) >= 6:
                        ssid = parts[0] if not parts[0].startswith('\\x') else "Hidden Network"
                        bssid = parts[1]  # This is the MAC address
                        
                        if self.is_valid_mac(bssid):
                            mac_addresses.append(bssid.lower())
                            device_info.append({
                                "mac": bssid.lower(),
                                "name": ssid,
                                "type": "WiFi Access Point"
                            })
                            self.device_names[bssid.lower()] = ssid
            
            return mac_addresses, device_info
            
        except subprocess.TimeoutExpired:
            logger.warning("⚠️  WiFi scan timeout")
            return [], []
        except FileNotFoundError:
            logger.warning("⚠️  Airport utility not found, trying alternative method")
            return self.scan_wifi_alternative()
        except Exception as e:
            logger.error(f"❌ WiFi scan error: {e}")
            return [], []
    
    def scan_wifi_alternative(self):
        """Alternative WiFi scanning method"""
        try:
            # Try using system_profiler for network info
            result = subprocess.run([
                'system_profiler', 'SPAirPortDataType'
            ], capture_output=True, text=True, timeout=10)
            
            mac_addresses = []
            device_info = []
            
            # Look for MAC addresses in the output
            mac_pattern = r'([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})'
            matches = re.findall(mac_pattern, result.stdout)
            
            for match in matches:
                mac = ''.join(match).replace('-', ':').lower()
                if self.is_valid_mac(mac) and mac not in mac_addresses:
                    mac_addresses.append(mac)
                    device_info.append({
                        "mac": mac,
                        "name": "Network Device",
                        "type": "WiFi Device"
                    })
            
            return mac_addresses, device_info
            
        except Exception as e:
            logger.error(f"❌ Alternative WiFi scan error: {e}")
            return [], []
    
    def scan_bluetooth_devices_macos(self):
        """Scan for Bluetooth devices on macOS"""
        try:
            # Use system_profiler to get Bluetooth info
            result = subprocess.run([
                'system_profiler', 'SPBluetoothDataType'
            ], capture_output=True, text=True, timeout=15)
            
            bluetooth_devices = []
            device_info = []
            
            lines = result.stdout.split('\n')
            current_device = None
            current_address = None
            
            for line in lines:
                line = line.strip()
                
                # Look for device names
                if ':' in line and 'Address' not in line and not line.startswith('Bluetooth'):
                    current_device = line.replace(':', '').strip()
                
                # Look for MAC addresses
                if 'Address:' in line:
                    address_match = re.search(r'([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})', line)
                    if address_match:
                        current_address = address_match.group().replace('-', ':').lower()
                        
                        if current_device and current_address:
                            bluetooth_devices.append(f"{current_device}_{current_address}")
                            device_info.append({
                                "id": f"{current_device}_{current_address}",
                                "name": current_device,
                                "address": current_address,
                                "type": "Bluetooth Device"
                            })
                            self.device_names[current_address] = current_device
                            
                        current_device = None
                        current_address = None
            
            return bluetooth_devices, device_info
            
        except subprocess.TimeoutExpired:
            logger.warning("⚠️  Bluetooth scan timeout")
            return [], []
        except Exception as e:
            logger.error(f"❌ Bluetooth scan error: {e}")
            return [], []
    
    def scan_local_network_devices(self):
        """Scan for devices on local network using ARP table"""
        try:
            result = subprocess.run(['arp', '-a'], capture_output=True, text=True, timeout=10)
            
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
                            "mac": mac,
                            "name": device_name,
                            "ip": ip,
                            "type": "Network Device"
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
            "001122": "Apple",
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
            "001D25": "Samsung",
            "002454": "Samsung",
            "00137F": "Samsung",
            "0007AB": "Samsung",
            "889FFD": "Samsung",
            "38892C": "Samsung",
            "E432CB": "Samsung",
            "1C666D": "Samsung",
            "187E3D": "Samsung",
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
            "device_details": device_details or {}  # Include device names and info
        }
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/attendance",
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ Real-time attendance sent successfully!")
                logger.info(f"   Students detected: {len(data.get('students_detected', []))}")
                if data.get('students_detected'):
                    logger.info(f"   Student IDs: {data['students_detected']}")
                return True
            else:
                logger.error(f"❌ Server error: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Network error: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            return False
    
    def start_realtime_scanning(self):
        """Start real-time scanning for actual devices"""
        logger.info("🚀 Real-Time Attendance Scanner Started")
        logger.info(f"   Device ID: {DEVICE_ID}")
        logger.info(f"   Classroom: {CLASSROOM_ID}")
        logger.info(f"   Backend: {BACKEND_URL}")
        logger.info("   Scanning for REAL WiFi + Bluetooth + Network devices...")
        logger.info("   Press Ctrl+C to stop.\n")
        
        scan_count = 0
        
        try:
            while True:
                scan_count += 1
                logger.info(f"📡 Real-Time Scan #{scan_count} - {datetime.now().strftime('%H:%M:%S')}")
                
                # Perform real scans
                wifi_macs, wifi_info = self.scan_wifi_devices_macos()
                bluetooth_ids, bluetooth_info = self.scan_bluetooth_devices_macos()
                network_macs, network_info = self.scan_local_network_devices()
                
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
                            'manufacturer': self.get_device_manufacturer(info['mac'])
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
                    logger.info(f"     {i+1}. {name} ({mac})")
                
                logger.info(f"   📱 Bluetooth Devices: {len(bluetooth_ids)}")
                for i, bt_id in enumerate(bluetooth_ids[:3]):
                    logger.info(f"     {i+1}. {bt_id}")
                
                logger.info(f"   🌐 Network Devices: {len(network_macs)}")
                for i, mac in enumerate(network_macs[:3]):
                    name = self.device_names.get(mac, "Unknown")
                    manufacturer = self.get_device_manufacturer(mac)
                    logger.info(f"     {i+1}. {name} ({manufacturer}) - {mac}")
                
                logger.info(f"   📊 Total Unique MACs: {len(all_macs)}")
                
                # Send to backend
                success = self.send_attendance_data(all_macs, bluetooth_ids, device_details)
                
                if not success:
                    logger.warning("⚠️  Failed to send data, will retry next scan")
                
                logger.info("")
                time.sleep(SCAN_INTERVAL)
                
        except KeyboardInterrupt:
            logger.info("\n🛑 Real-time scanning stopped by user")
        except Exception as e:
            logger.error(f"❌ Fatal error: {e}")
        finally:
            logger.info("👋 Real-time scanner stopped!")

def main():
    """Main function"""
    print("🔍 Starting REAL-TIME device scanner...")
    print("This will scan for actual WiFi, Bluetooth, and network devices")
    print("in your environment (not demo data).\n")
    
    scanner = RealTimeScanner()
    scanner.start_realtime_scanning()

if __name__ == "__main__":
    main()