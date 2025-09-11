#!/usr/bin/env python3
"""
Raspberry Pi WiFi and Bluetooth Scanner
Step 1: Basic WiFi and Bluetooth device detection
Following hybrid verification priority: WiFi MAC → Bluetooth → RFID
"""

import time
import subprocess
import re
import json
import os
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration for Pi scanning
SCAN_INTERVAL = 10  # seconds between scans
WIFI_INTERFACE = "wlan0"  # WiFi interface name on Pi

class PiScanner:
    def __init__(self):
        self.device_cache = {}  # Cache for device names
        self.check_pi_requirements()
        
    def check_pi_requirements(self):
        """Check if this is actually a Raspberry Pi and has required tools"""
        logger.info("🔍 Checking Raspberry Pi setup...")
        
        # Check if running on actual Pi
        try:
            with open('/proc/cpuinfo', 'r') as f:
                cpuinfo = f.read()
                if 'Raspberry Pi' in cpuinfo or 'BCM' in cpuinfo:
                    logger.info("✅ Running on Raspberry Pi")
                else:
                    logger.warning("⚠️  Not running on Raspberry Pi - this is for testing only")
        except:
            logger.warning("⚠️  Cannot verify Pi hardware")
        
        # Check required commands for WiFi and Bluetooth
        required_commands = {
            'iwlist': 'wireless-tools',
            'hcitool': 'bluez',
            'bluetoothctl': 'bluez',
            'arp': 'net-tools'
        }
        
        missing_tools = []
        for cmd, package in required_commands.items():
            if subprocess.call(['which', cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) != 0:
                missing_tools.append(f"{cmd} (install: sudo apt install {package})")
        
        if missing_tools:
            logger.error("❌ Missing required tools:")
            for tool in missing_tools:
                logger.error(f"   - {tool}")
            logger.error("Install missing tools before running scanner")
            return False
        
        logger.info("✅ All required tools available")
        return True
    
    def scan_wifi_devices(self):
        """
        Priority 1: WiFi MAC address detection
        Scan for WiFi networks and connected devices using iwlist
        """
        logger.info("📶 Scanning WiFi devices (Priority 1)...")
        
        try:
            # Run iwlist scan to get nearby WiFi networks
            result = subprocess.run(
                ['sudo', 'iwlist', WIFI_INTERFACE, 'scan'],
                capture_output=True,
                text=True,
                timeout=20
            )
            
            if result.returncode != 0:
                logger.error(f"❌ WiFi scan failed: {result.stderr}")
                return []
            
            wifi_devices = []
            lines = result.stdout.split('\n')
            current_ap = {}
            
            for line in lines:
                line = line.strip()
                
                # New access point
                if line.startswith('Cell ') and 'Address:' in line:
                    # Save previous AP if exists
                    if current_ap.get('mac'):
                        wifi_devices.append(current_ap)
                    
                    # Start new AP
                    mac_match = re.search(r'([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})', line)
                    if mac_match:
                        current_ap = {
                            'mac': mac_match.group().lower().replace('-', ':'),
                            'type': 'WiFi_AP',
                            'name': 'Unknown',
                            'signal': 'Unknown',
                            'detection_method': 'wifi_scan'
                        }
                
                # Extract SSID (network name)
                elif line.startswith('ESSID:') and current_ap:
                    ssid = line.split('ESSID:')[1].strip().strip('\"')
                    if ssid and ssid != '<hidden>':
                        current_ap['name'] = ssid
                
                # Extract signal strength
                elif 'Signal level=' in line and current_ap:
                    signal_match = re.search(r'Signal level=([^\\s]+)', line)
                    if signal_match:
                        current_ap['signal'] = signal_match.group(1)
            
            # Don't forget the last AP
            if current_ap.get('mac'):
                wifi_devices.append(current_ap)
            
            # Filter valid MAC addresses
            valid_devices = [d for d in wifi_devices if self.is_valid_mac(d['mac'])]
            
            logger.info(f"   Found {len(valid_devices)} WiFi devices:")
            for i, device in enumerate(valid_devices[:5]):  # Show first 5
                logger.info(f"     {i+1}. {device['name']} - {device['mac']} ({device['signal']})")
            
            return valid_devices
            
        except subprocess.TimeoutExpired:
            logger.warning("⚠️  WiFi scan timeout")
            return []
        except Exception as e:
            logger.error(f"❌ WiFi scan error: {e}")
            return []
    
    def scan_bluetooth_devices(self):
        """
        Priority 2: Bluetooth device detection
        Scan for Bluetooth devices using hcitool
        """
        logger.info("📱 Scanning Bluetooth devices (Priority 2)...")
        
        try:
            # First, make sure Bluetooth is up
            subprocess.run(['sudo', 'hciconfig', 'hci0', 'up'], 
                         capture_output=True, timeout=5)
            
            # Use hcitool scan for discoverable devices
            result = subprocess.run(
                ['sudo', 'hcitool', 'scan', '--length=8'],
                capture_output=True,
                text=True,
                timeout=20
            )
            
            bluetooth_devices = []
            
            if result.returncode != 0:
                logger.warning(f"⚠️  Bluetooth scan warning: {result.stderr}")
                # Try BLE scan as backup
                return self.scan_bluetooth_le()
            
            lines = result.stdout.split('\n')
            for line in lines:
                line = line.strip()
                if line and ':' in line and len(line) > 17:
                    # Parse: "AA:BB:CC:DD:EE:FF    Device Name"
                    parts = line.split(None, 1)
                    if len(parts) >= 1:
                        bt_mac = parts[0].strip()
                        bt_name = parts[1].strip() if len(parts) > 1 else f"BT_Device_{bt_mac[-5:].replace(':', '')}"
                        
                        if self.is_valid_mac(bt_mac):
                            bluetooth_devices.append({
                                'mac': bt_mac.lower(),
                                'name': bt_name,
                                'type': 'Bluetooth_Classic',
                                'detection_method': 'bluetooth_scan'
                            })
            
            logger.info(f"   Found {len(bluetooth_devices)} Bluetooth devices:")
            for i, device in enumerate(bluetooth_devices[:5]):  # Show first 5
                logger.info(f"     {i+1}. {device['name']} - {device['mac']}")
            
            return bluetooth_devices
            
        except subprocess.TimeoutExpired:
            logger.warning("⚠️  Bluetooth scan timeout")
            return []
        except Exception as e:
            logger.error(f"❌ Bluetooth scan error: {e}")
            return []
    
    def scan_bluetooth_le(self):
        """Scan for Bluetooth Low Energy devices as backup"""
        logger.info("   🔄 Trying BLE scan...")
        
        try:
            # Use hcitool lescan for BLE devices
            process = subprocess.Popen(
                ['sudo', 'hcitool', 'lescan'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Let it scan for 8 seconds
            time.sleep(8)
            process.terminate()
            
            bluetooth_devices = []
            
            try:
                stdout, stderr = process.communicate(timeout=2)
                
                lines = stdout.split('\n')
                for line in lines:
                    line = line.strip()
                    if line and ':' in line and len(line) > 17:
                        parts = line.split(None, 1)
                        if len(parts) >= 1:
                            bt_mac = parts[0].strip()
                            bt_name = parts[1].strip() if len(parts) > 1 else f"BLE_Device_{bt_mac[-5:].replace(':', '')}"
                            
                            if self.is_valid_mac(bt_mac):
                                bluetooth_devices.append({
                                    'mac': bt_mac.lower(),
                                    'name': bt_name,
                                    'type': 'Bluetooth_LE',
                                    'detection_method': 'bluetooth_le_scan'
                                })
            
            except subprocess.TimeoutExpired:
                process.kill()
            
            logger.info(f"   Found {len(bluetooth_devices)} BLE devices")
            return bluetooth_devices
            
        except Exception as e:
            logger.error(f"❌ BLE scan error: {e}")
            return []
    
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
    
    def check_himanshu_device(self, devices):
        """Check if Himanshu's device is detected"""
        himanshu_mac = "60:ff:9e:3c:dd:28"
        himanshu_devices = []
        
        for device in devices:
            if device['mac'].startswith("60:ff:9e"):
                himanshu_devices.append(device)
                if device['mac'] == himanshu_mac:
                    logger.info(f"   🎯 🎉 HIMANSHU'S DEVICE DETECTED: {device['mac']} via {device['detection_method']}")
        
        return himanshu_devices
    
    def start_scanning(self):
        """Start the Pi scanning process"""
        logger.info("🍓 Starting Raspberry Pi WiFi & Bluetooth Scanner")
        logger.info("   Following hybrid verification priority:")
        logger.info("   1️⃣ WiFi MAC address detection")
        logger.info("   2️⃣ Bluetooth device detection")
        logger.info("   3️⃣ RFID (backup - will be added later)")
        logger.info(f"   🎯 Looking for Himanshu's device: 60:ff:9e:3c:dd:28")
        logger.info("   Press Ctrl+C to stop.\n")
        
        scan_count = 0
        
        try:
            while True:
                scan_count += 1
                logger.info(f"📡 Scan #{scan_count} - {datetime.now().strftime('%H:%M:%S')}")
                logger.info("=" * 50)
                
                # Priority 1: WiFi scanning
                wifi_devices = self.scan_wifi_devices()
                himanshu_wifi = self.check_himanshu_device(wifi_devices)
                
                # Priority 2: Bluetooth scanning
                bluetooth_devices = self.scan_bluetooth_devices()
                himanshu_bluetooth = self.check_himanshu_device(bluetooth_devices)
                
                # Summary for this scan
                total_devices = len(wifi_devices) + len(bluetooth_devices)
                himanshu_detected = len(himanshu_wifi) + len(himanshu_bluetooth)
                
                logger.info(f"📊 Scan Summary:")
                logger.info(f"   WiFi devices: {len(wifi_devices)}")
                logger.info(f"   Bluetooth devices: {len(bluetooth_devices)}")
                logger.info(f"   Total devices: {total_devices}")
                logger.info(f"   Himanshu devices detected: {himanshu_detected}")
                
                if himanshu_detected > 0:
                    logger.info("   🎯 ATTENDANCE STATUS: PRESENT ✅")
                else:
                    logger.info("   ❌ ATTENDANCE STATUS: NOT DETECTED")
                
                logger.info("")
                time.sleep(SCAN_INTERVAL)
                
        except KeyboardInterrupt:
            logger.info("\n🛑 Scanning stopped by user")
        except Exception as e:
            logger.error(f"❌ Fatal error: {e}")
        finally:
            logger.info("👋 Pi scanner stopped!")

def main():
    """Main function"""
    # Check if running as root (required for WiFi/Bluetooth scanning)
    if os.geteuid() != 0:
        print("❌ This script must be run as root (use sudo)")
        print("   Run: sudo python3 pi_wifi_bluetooth_scanner.py")
        return
    
    print("🍓 Raspberry Pi WiFi & Bluetooth Scanner")
    print("🎯 Step 1: Basic device detection")
    print("   This will scan for WiFi and Bluetooth devices")
    print("   Following the hybrid verification priority order")
    print("")
    
    scanner = PiScanner()
    scanner.start_scanning()

if __name__ == "__main__":
    main()