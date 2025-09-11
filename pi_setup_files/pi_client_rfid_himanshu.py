#!/usr/bin/env python3
"""
Smart Hybrid Attendance System - Raspberry Pi Scanner
Configured for Himanshu Dandekar's Setup

This scanner implements the complete hybrid detection system:
1. WiFi MAC address scanning (Primary method)
2. Bluetooth device scanning (Secondary method)  
3. RFID card scanning (Backup method with teacher approval)

Hardware Requirements:
- Raspberry Pi 4 with WiFi and Bluetooth
- MFRC522 RFID reader (optional)
- GPIO connections for RFID

Network: Tailscale VPN for secure connection
"""

import time
import json
import requests
import subprocess
import logging
from datetime import datetime
from typing import List, Dict, Optional

# Configuration for Himanshu's setup
BACKEND_URL = "http://100.104.166.12:8000"  # Your Tailscale IP
DEVICE_ID = "PI_HIMANSHU_MAIN"
CLASSROOM_ID = "ROOM_A_101"
API_KEY = "himanshu-pi-2024"

# Scanner settings
SCAN_INTERVAL = 30  # seconds between scans
WIFI_INTERFACE = "wlan0"
BLUETOOTH_SCAN_TIME = 10  # seconds

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/attendance_scanner.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class HybridAttendanceScanner:
    def __init__(self):
        self.last_scan_data = {}
        self.rfid_enabled = False
        self.init_rfid()
        
    def init_rfid(self):
        """Initialize RFID reader if available"""
        try:
            # Try to import MFRC522 library
            import RPi.GPIO as GPIO
            from mfrc522 import SimpleMFRC522
            
            self.rfid_reader = SimpleMFRC522()
            self.rfid_enabled = True
            logger.info("✅ RFID reader initialized")
            
        except ImportError:
            logger.info("⚠️  RFID library not available - install: pip3 install mfrc522")
            self.rfid_enabled = False
        except Exception as e:
            logger.warning(f"⚠️  RFID initialization failed: {e}")
            self.rfid_enabled = False
    
    def scan_wifi_devices(self) -> List[str]:
        """Scan for WiFi devices using MAC addresses"""
        try:
            logger.info("📡 Scanning WiFi devices...")
            
            # Method 1: Using arp-scan (most reliable)
            try:
                result = subprocess.run([
                    'sudo', 'arp-scan', '-l', '-I', WIFI_INTERFACE
                ], capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    mac_addresses = []
                    for line in result.stdout.split('\n'):
                        if ':' in line and len(line.split()) >= 2:
                            mac = line.split()[1]
                            if self.is_valid_mac(mac):
                                mac_addresses.append(mac.lower())
                    
                    logger.info(f"   Found {len(mac_addresses)} WiFi devices via arp-scan")
                    return mac_addresses
                    
            except (subprocess.TimeoutExpired, FileNotFoundError):
                pass
            
            # Method 2: Using iwlist scan (fallback)
            try:
                result = subprocess.run([
                    'sudo', 'iwlist', WIFI_INTERFACE, 'scan'
                ], capture_output=True, text=True, timeout=15)
                
                if result.returncode == 0:
                    mac_addresses = []
                    for line in result.stdout.split('\n'):
                        if 'Address:' in line:
                            parts = line.split('Address: ')
                            if len(parts) > 1:
                                mac = parts[1].strip()
                                if self.is_valid_mac(mac):
                                    mac_addresses.append(mac.lower())
                    
                    logger.info(f"   Found {len(mac_addresses)} WiFi devices via iwlist")
                    return list(set(mac_addresses))  # Remove duplicates
                    
            except (subprocess.TimeoutExpired, FileNotFoundError):
                pass
            
            # Method 3: Check ARP table (last resort)
            try:
                result = subprocess.run(['arp', '-a'], capture_output=True, text=True)
                if result.returncode == 0:
                    mac_addresses = []
                    for line in result.stdout.split('\n'):
                        if 'wlan0' in line or WIFI_INTERFACE in line:
                            parts = line.split()
                            for part in parts:
                                if ':' in part and len(part.split(':')) == 6:
                                    mac = part.strip('()')
                                    if self.is_valid_mac(mac):
                                        mac_addresses.append(mac.lower())
                    
                    logger.info(f"   Found {len(mac_addresses)} WiFi devices via ARP table")
                    return list(set(mac_addresses))
            except:
                pass
            
            logger.warning("⚠️  No WiFi scanning method worked")
            return []
            
        except Exception as e:
            logger.error(f"❌ WiFi scanning error: {e}")
            return []
    
    def scan_bluetooth_devices(self) -> List[str]:
        """Scan for Bluetooth devices"""
        try:
            logger.info("🔵 Scanning Bluetooth devices...")
            
            # Method 1: Using hcitool (most common)
            try:
                # Enable Bluetooth if not already
                subprocess.run(['sudo', 'hciconfig', 'hci0', 'up'], 
                             capture_output=True)
                
                # Perform scan
                result = subprocess.run([
                    'timeout', str(BLUETOOTH_SCAN_TIME), 
                    'sudo', 'hcitool', 'scan'
                ], capture_output=True, text=True)
                
                bluetooth_ids = []
                for line in result.stdout.split('\n'):
                    if ':' in line and len(line.strip()) > 0:
                        parts = line.strip().split('\t')
                        if len(parts) >= 2:
                            bt_mac = parts[0].strip()
                            bt_name = parts[1].strip() if len(parts) > 1 else f"Device_{bt_mac[-5:]}"
                            
                            if self.is_valid_mac(bt_mac):
                                bluetooth_id = f"{bt_name}_{bt_mac}"
                                bluetooth_ids.append(bluetooth_id)
                
                logger.info(f"   Found {len(bluetooth_ids)} Bluetooth devices")
                return bluetooth_ids
                
            except subprocess.TimeoutExpired:
                logger.info("   Bluetooth scan timeout (normal)")
                return []
            except FileNotFoundError:
                logger.warning("⚠️  hcitool not found - install: sudo apt install bluez")
                return []
                
        except Exception as e:
            logger.error(f"❌ Bluetooth scanning error: {e}")
            return []
    
    def scan_rfid_card(self) -> Optional[str]:
        """Scan for RFID card"""
        if not self.rfid_enabled:
            return None
            
        try:
            logger.info("🏷️  Checking for RFID card...")
            
            # Non-blocking RFID read with timeout
            import select
            import sys
            
            # This is a simplified RFID check - in real implementation,
            # you'd need proper MFRC522 polling
            try:
                # Try to read RFID card (non-blocking)
                id, text = self.rfid_reader.read_no_block()
                if id:
                    rfid_tag = f"RFID_{id}"
                    logger.info(f"   RFID card detected: {rfid_tag}")
                    return rfid_tag
            except:
                pass
                
            return None
            
        except Exception as e:
            logger.error(f"❌ RFID scanning error: {e}")
            return None
    
    def is_valid_mac(self, mac: str) -> bool:
        """Validate MAC address format"""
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
    
    def send_attendance_data(self, mac_addresses: List[str], 
                           bluetooth_ids: List[str], 
                           rfid_tag: Optional[str] = None) -> bool:
        """Send attendance data to backend"""
        try:
            payload = {
                "device_id": DEVICE_ID,
                "classroom_id": CLASSROOM_ID,
                "mac_addresses": mac_addresses,
                "bluetooth_ids": bluetooth_ids,
                "rfid_tag": rfid_tag,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "api_key": API_KEY,
                "device_details": {
                    # Add device information for better tracking
                    **{mac: f"WiFi_Device_{mac[-5:]}" for mac in mac_addresses},
                    **{bt_id: f"BT_Device_{bt_id.split('_')[0]}" for bt_id in bluetooth_ids}
                }
            }
            
            logger.info(f"📤 Sending attendance data to backend...")
            logger.info(f"   WiFi devices: {len(mac_addresses)}")
            logger.info(f"   Bluetooth devices: {len(bluetooth_ids)}")
            if rfid_tag:
                logger.info(f"   RFID card: {rfid_tag}")
            
            response = requests.post(
                f"{BACKEND_URL}/api/attendance", 
                json=payload, 
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                students_detected = data.get('students_detected', [])
                class_info = data.get('class_info', {})
                
                logger.info("✅ Attendance data sent successfully!")
                logger.info(f"   Students detected: {len(students_detected)}")
                
                if students_detected:
                    logger.info(f"   Student IDs: {students_detected}")
                    
                # Check if it's class time
                if not class_info.get('is_valid_time', True):
                    logger.info(f"   ℹ️  Outside class time: {class_info.get('reason', 'Unknown')}")
                else:
                    attendance_status = class_info.get('attendance_status', 'on_time')
                    logger.info(f"   📚 Class status: {attendance_status}")
                
                # Handle RFID approval if needed
                if rfid_tag and not students_detected:
                    self.request_rfid_approval(rfid_tag)
                
                return True
            else:
                logger.error(f"❌ Backend error: {response.status_code}")
                logger.error(f"   Response: {response.text}")
                return False
                
        except requests.exceptions.ConnectionError:
            logger.error(f"❌ Cannot connect to backend: {BACKEND_URL}")
            logger.error("   Check if backend server is running and accessible")
            return False
        except Exception as e:
            logger.error(f"❌ Error sending attendance data: {e}")
            return False
    
    def request_rfid_approval(self, rfid_tag: str):
        """Request teacher approval for RFID attendance"""
        try:
            # Extract student ID from RFID tag (format: RFID_USER_123 or RFID_123)
            student_id = None
            if rfid_tag.startswith("RFID_USER_"):
                student_id = int(rfid_tag.split("_")[-1])
            elif rfid_tag.startswith("RFID_"):
                student_id = int(rfid_tag.split("_")[-1])
            
            if not student_id:
                logger.warning(f"⚠️  Cannot extract student ID from RFID tag: {rfid_tag}")
                return
            
            approval_payload = {
                "student_id": student_id,
                "rfid_tag": rfid_tag,
                "classroom_id": CLASSROOM_ID,
                "device_id": DEVICE_ID,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "reason": "WiFi and Bluetooth detection failed - using RFID backup method"
            }
            
            logger.info(f"📋 Requesting teacher approval for RFID: {rfid_tag}")
            
            response = requests.post(
                f"{BACKEND_URL}/attendance/rfid-approval-request",
                json=approval_payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info("✅ RFID approval request sent to teacher")
                logger.info(f"   Approval ID: {data.get('approval_id')}")
                logger.info(f"   Student: {data.get('student_name', 'Unknown')}")
            else:
                logger.error(f"❌ RFID approval request failed: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Error requesting RFID approval: {e}")
    
    def run_scanner(self):
        """Main scanner loop"""
        logger.info("🚀 Starting Smart Hybrid Attendance Scanner")
        logger.info("=" * 60)
        logger.info(f"Device ID: {DEVICE_ID}")
        logger.info(f"Classroom: {CLASSROOM_ID}")
        logger.info(f"Backend: {BACKEND_URL}")
        logger.info(f"Scan Interval: {SCAN_INTERVAL} seconds")
        logger.info("=" * 60)
        
        # Test backend connection
        try:
            response = requests.get(f"{BACKEND_URL}/", timeout=5)
            if response.status_code == 200:
                logger.info("✅ Backend connection successful")
                data = response.json()
                logger.info(f"   {data.get('message', 'Smart Attendance System')}")
            else:
                logger.error(f"❌ Backend connection failed: {response.status_code}")
                return
        except Exception as e:
            logger.error(f"❌ Cannot connect to backend: {e}")
            logger.error("   Make sure backend server is running and accessible")
            return
        
        scan_count = 0
        
        while True:
            try:
                scan_count += 1
                logger.info(f"\n🔄 Scan #{scan_count} - {datetime.now().strftime('%H:%M:%S')}")
                logger.info("-" * 40)
                
                # 1. Scan WiFi devices (Primary method)
                mac_addresses = self.scan_wifi_devices()
                
                # 2. Scan Bluetooth devices (Secondary method)
                bluetooth_ids = self.scan_bluetooth_devices()
                
                # 3. Check for RFID card (Backup method)
                rfid_tag = self.scan_rfid_card()
                
                # Send data if any devices detected OR RFID card present
                if mac_addresses or bluetooth_ids or rfid_tag:
                    success = self.send_attendance_data(mac_addresses, bluetooth_ids, rfid_tag)
                    
                    if success:
                        logger.info("✅ Scan cycle completed successfully")
                    else:
                        logger.warning("⚠️  Scan cycle completed with errors")
                else:
                    logger.info("ℹ️  No devices detected - skipping backend call")
                
                # Wait for next scan
                logger.info(f"⏳ Waiting {SCAN_INTERVAL} seconds for next scan...")
                time.sleep(SCAN_INTERVAL)
                
            except KeyboardInterrupt:
                logger.info("\n🛑 Scanner stopped by user")
                break
            except Exception as e:
                logger.error(f"❌ Scan error: {e}")
                logger.info(f"⏳ Waiting {SCAN_INTERVAL} seconds before retry...")
                time.sleep(SCAN_INTERVAL)
        
        logger.info("👋 Smart Hybrid Attendance Scanner stopped")

def main():
    """Main function"""
    print("🍓 Smart Hybrid Attendance System - Raspberry Pi Scanner")
    print("Configured for Himanshu Dandekar's Setup")
    print("=" * 60)
    
    scanner = HybridAttendanceScanner()
    scanner.run_scanner()

if __name__ == "__main__":
    main()