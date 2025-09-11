#!/usr/bin/env python3
"""
Smart Hybrid Attendance System - Raspberry Pi 4 Client with RFID
Supports WiFi MAC scanning, Bluetooth scanning, and RFID card reading

Hardware Requirements:
- Raspberry Pi 4 (2GB or higher)
- RFID RC522 Reader Module
- Jumper wires for connections

GPIO Connections for RC522 RFID Reader:
- VCC -> 3.3V (Pin 1)
- RST -> GPIO 25 (Pin 22)
- GND -> GND (Pin 6)
- MISO -> GPIO 9 (Pin 21)
- MOSI -> GPIO 10 (Pin 19)
- SCK -> GPIO 11 (Pin 23)
- SDA -> GPIO 8 (Pin 24)
"""

import time
import json
import requests
import subprocess
import threading
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Try to import RFID libraries (install with: pip install mfrc522)
try:
    import RPi.GPIO as GPIO
    from mfrc522 import SimpleMFRC522
    RFID_AVAILABLE = True
    logger.info("✅ RFID libraries loaded successfully")
except ImportError as e:
    RFID_AVAILABLE = False
    logger.warning(f"⚠️  RFID libraries not available: {e}")
    logger.warning("   Install with: sudo pip3 install mfrc522")

# Configuration - Update these for your setup
BACKEND_URL = "http://100.104.166.12:8000"  # Your Tailscale IP
DEVICE_ID = "PI_HIMANSHU_MAIN"
CLASSROOM_ID = "ROOM_A_101"
API_KEY = "himanshu-pi-2024"  # Your device API key

# Scanning configuration
SCAN_INTERVAL = 10  # seconds between scans
WIFI_INTERFACE = "wlan0"  # WiFi interface name

class AttendanceScanner:
    def __init__(self):
        self.rfid_reader = None
        self.last_rfid_scan = None
        self.scanning = False
        
        # Initialize RFID if available
        if RFID_AVAILABLE:
            try:
                self.rfid_reader = SimpleMFRC522()
                logger.info("✅ RFID reader initialized")
            except Exception as e:
                logger.error(f"❌ Failed to initialize RFID reader: {e}")
                self.rfid_reader = None
        
    def scan_wifi_devices(self):
        """Scan for WiFi MAC addresses using iwlist"""
        try:
            # Run iwlist scan to get nearby devices
            result = subprocess.run(
                ['sudo', 'iwlist', WIFI_INTERFACE, 'scan'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            mac_addresses = []
            lines = result.stdout.split('\n')
            
            for line in lines:
                if 'Address:' in line and 'Cell' in line:
                    # Extract MAC address from line like: "Cell 01 - Address: AA:BB:CC:DD:EE:FF"
                    mac = line.split('Address: ')[1].strip()
                    if self.is_valid_mac(mac):
                        mac_addresses.append(mac.lower())
            
            return list(set(mac_addresses))  # Remove duplicates
            
        except subprocess.TimeoutExpired:
            logger.warning("⚠️  WiFi scan timeout")
            return []
        except Exception as e:
            logger.error(f"❌ WiFi scan error: {e}")
            return []
    
    def scan_bluetooth_devices(self):
        """Scan for Bluetooth devices using hcitool"""
        try:
            # Run hcitool scan to find nearby Bluetooth devices
            result = subprocess.run(
                ['sudo', 'hcitool', 'scan'],
                capture_output=True,
                text=True,
                timeout=15
            )
            
            bluetooth_ids = []
            lines = result.stdout.split('\n')
            
            for line in lines:
                if ':' in line and len(line.strip()) > 0:
                    parts = line.strip().split('\t')
                    if len(parts) >= 2:
                        bt_mac = parts[0].strip()
                        bt_name = parts[1].strip() if len(parts) > 1 else bt_mac
                        if self.is_valid_mac(bt_mac):
                            bluetooth_ids.append(f"{bt_name}_{bt_mac}")
            
            return bluetooth_ids
            
        except subprocess.TimeoutExpired:
            logger.warning("⚠️  Bluetooth scan timeout")
            return []
        except Exception as e:
            logger.error(f"❌ Bluetooth scan error: {e}")
            return []
    
    def scan_rfid_card(self):
        """Read RFID card if available"""
        if not self.rfid_reader:
            return None
            
        try:
            # Non-blocking RFID read with timeout
            GPIO.setwarnings(False)
            
            # Check if card is present (this is a quick check)
            # The SimpleMFRC522 library doesn't have a great non-blocking method
            # So we'll use a threading approach with timeout
            
            card_data = None
            
            def read_card():
                nonlocal card_data
                try:
                    id, text = self.rfid_reader.read_no_block()
                    if id:
                        card_data = f"RFID_{id}"
                except:
                    pass
            
            # Try to read for up to 2 seconds
            thread = threading.Thread(target=read_card)
            thread.daemon = True
            thread.start()
            thread.join(timeout=2)
            
            return card_data
            
        except Exception as e:
            logger.error(f"❌ RFID scan error: {e}")
            return None
    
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
    
    def send_attendance_data(self, mac_addresses, bluetooth_ids, rfid_tag=None):
        """Send attendance data to backend"""
        payload = {
            "device_id": DEVICE_ID,
            "classroom_id": CLASSROOM_ID,
            "mac_addresses": mac_addresses,
            "bluetooth_ids": bluetooth_ids,
            "rfid_tag": rfid_tag,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "api_key": API_KEY
        }
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/attendance",
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ Attendance sent successfully!")
                logger.info(f"   Students detected: {len(data.get('students_detected', []))}")
                if data.get('students_detected'):
                    logger.info(f"   Student IDs: {data['students_detected']}")
                
                # Check if class is in session
                if not data.get('class_info', {}).get('is_valid_time', True):
                    logger.warning(f"⚠️  {data.get('class_info', {}).get('reason', 'Outside class time')}")
                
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
    
    def request_rfid_approval(self, rfid_tag, student_name=None):
        """Request teacher approval for RFID attendance"""
        # First, try to find student by RFID tag (simplified mapping)
        student_id = self.extract_student_id_from_rfid(rfid_tag)
        
        payload = {
            "student_id": student_id,
            "rfid_tag": rfid_tag,
            "classroom_id": CLASSROOM_ID,
            "device_id": DEVICE_ID,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "reason": "Student using RFID backup method - WiFi/Bluetooth detection failed"
        }
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/attendance/rfid-approval-request",
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ RFID approval request sent!")
                logger.info(f"   Approval ID: {data.get('approval_id')}")
                logger.info(f"   Student: {data.get('student_name', 'Unknown')}")
                logger.info(f"   Status: {data.get('status')}")
                logger.info(f"   ⏳ Waiting for teacher approval...")
                return data.get('approval_id')
            else:
                logger.error(f"❌ RFID approval request failed: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"❌ RFID approval request error: {e}")
            return None
    
    def extract_student_id_from_rfid(self, rfid_tag):
        """Extract student ID from RFID tag (demo implementation)"""
        # In a real system, you'd have a mapping database
        # For demo, we'll assume RFID format is RFID_123 where 123 is student ID
        try:
            if rfid_tag.startswith('RFID_'):
                return int(rfid_tag.split('_')[1])
            else:
                # Default to a demo student ID
                return 3  # Bob's ID from demo data
        except:
            return 3  # Default fallback
    
    def start_scanning(self):
        """Start the main scanning loop"""
        logger.info("🚀 Smart Hybrid Attendance Scanner Started")
        logger.info(f"   Device ID: {DEVICE_ID}")
        logger.info(f"   Classroom: {CLASSROOM_ID}")
        logger.info(f"   Backend: {BACKEND_URL}")
        logger.info(f"   RFID Available: {'Yes' if self.rfid_reader else 'No'}")
        logger.info("   Press Ctrl+C to stop.\n")
        
        self.scanning = True
        scan_count = 0
        
        try:
            while self.scanning:
                scan_count += 1
                logger.info(f"📡 Scan #{scan_count} - {datetime.now().strftime('%H:%M:%S')}")
                
                # Perform all scans
                wifi_devices = self.scan_wifi_devices()
                bluetooth_devices = self.scan_bluetooth_devices()
                rfid_card = self.scan_rfid_card()
                
                # Log results
                logger.info(f"   WiFi devices: {len(wifi_devices)}")
                if wifi_devices:
                    logger.info(f"     MACs: {wifi_devices[:3]}{'...' if len(wifi_devices) > 3 else ''}")
                
                logger.info(f"   Bluetooth devices: {len(bluetooth_devices)}")
                if bluetooth_devices:
                    logger.info(f"     IDs: {bluetooth_devices[:2]}{'...' if len(bluetooth_devices) > 2 else ''}")
                
                if rfid_card:
                    logger.info(f"   RFID card: {rfid_card}")
                    # If RFID is detected but no WiFi/Bluetooth, request approval
                    if not wifi_devices and not bluetooth_devices:
                        logger.info(f"   🏷️ No WiFi/Bluetooth detected - requesting teacher approval for RFID")
                        approval_id = self.request_rfid_approval(rfid_card)
                        if approval_id:
                            logger.info(f"   📲 Teacher will receive approval request #{approval_id}")
                
                # Send to backend (normal attendance processing)
                success = self.send_attendance_data(wifi_devices, bluetooth_devices, rfid_card)
                
                if not success:
                    logger.warning("⚠️  Failed to send data, will retry next scan")
                
                logger.info("")
                time.sleep(SCAN_INTERVAL)
                
        except KeyboardInterrupt:
            logger.info("\n🛑 Scanning stopped by user")
        except Exception as e:
            logger.error(f"❌ Fatal error: {e}")
        finally:
            self.stop_scanning()
    
    def stop_scanning(self):
        """Stop scanning and cleanup"""
        self.scanning = False
        if RFID_AVAILABLE and self.rfid_reader:
            try:
                GPIO.cleanup()
                logger.info("✅ GPIO cleanup completed")
            except:
                pass
        logger.info("👋 Goodbye!")

def main():
    """Main function"""
    # Check if running as root (required for WiFi/Bluetooth scanning)
    import os
    if os.geteuid() != 0:
        logger.error("❌ This script must be run as root (use sudo)")
        logger.error("   Run: sudo python3 pi_client_rfid.py")
        return
    
    # Validate configuration
    if "100.x.x.x" in BACKEND_URL or "192.168.1.x" in BACKEND_URL or "YOUR_SERVER_IP" in BACKEND_URL:
        logger.error("❌ Please update BACKEND_URL with your actual server IP address")
        logger.error(f"   Current: {BACKEND_URL}")
        logger.error("   Tailscale IP: Find with 'tailscale ip -4' on your main computer")
        logger.error("   Local IP: Find with 'ifconfig' (Mac/Linux) or 'ipconfig' (Windows)")
        logger.error("   Example: http://100.64.1.23:8000 (Tailscale) or http://192.168.1.100:8000 (Local)")
        return
    
    if API_KEY == "your_device_api_key_here":
        logger.warning("⚠️  Please update API_KEY with your actual device API key")
        logger.warning("   You can continue for testing, but device verification may fail")
    
    # Start scanner
    scanner = AttendanceScanner()
    scanner.start_scanning()

if __name__ == "__main__":
    main()