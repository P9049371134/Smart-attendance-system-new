#!/usr/bin/env python3
"""
Raspberry Pi Persistent Connection Manager for Smart Attendance System
Automatically reconnects to the backend if connection is lost
Monitors connection health and restarts scanning if needed

Usage:
  sudo python3 pi_reconnect_script.py
"""

import time
import json
import requests
import subprocess
import logging
import threading
from datetime import datetime, timedelta
import signal
import sys

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/pi_attendance.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration for Himanshu's Pi
BACKEND_URL = "http://100.104.166.12:8000"
DEVICE_ID = "PI_HIMANSHU_MAIN"
CLASSROOM_ID = "ROOM_A_101"
API_KEY = "himanshu-pi-2024"

# Connection settings
SCAN_INTERVAL = 30  # seconds between scans
CONNECTION_CHECK_INTERVAL = 60  # seconds between connection checks
MAX_RETRY_ATTEMPTS = 5
RETRY_DELAY = 10  # seconds

class PersistentAttendanceScanner:
    def __init__(self):
        self.running = False
        self.connection_healthy = False
        self.last_successful_scan = None
        self.failed_attempts = 0
        self.scan_count = 0
        
    def check_backend_connection(self):
        """Test if backend is reachable"""
        try:
            response = requests.get(f"{BACKEND_URL}/", timeout=10)
            if response.status_code == 200:
                self.connection_healthy = True
                self.failed_attempts = 0
                return True
            else:
                logger.warning(f"⚠️ Backend returned status {response.status_code}")
                return False
        except Exception as e:
            self.connection_healthy = False
            logger.error(f"❌ Backend connection failed: {e}")
            return False
    
    def scan_wifi_devices(self):
        """Scan for WiFi MAC addresses"""
        try:
            # Use arp-scan for better device detection
            result = subprocess.run(
                ['sudo', 'arp-scan', '-l'],
                capture_output=True,
                text=True,
                timeout=15
            )
            
            mac_addresses = []
            for line in result.stdout.split('\n'):
                if ':' in line and len(line.strip()) > 10:
                    parts = line.split()
                    if len(parts) >= 2:
                        mac = parts[1].lower()
                        if self.is_valid_mac(mac):
                            mac_addresses.append(mac)
            
            return list(set(mac_addresses))
            
        except Exception as e:
            logger.error(f"❌ WiFi scan error: {e}")
            return []
    
    def scan_bluetooth_devices(self):
        """Scan for Bluetooth devices"""
        try:
            result = subprocess.run(
                ['sudo', 'hcitool', 'scan'],
                capture_output=True,
                text=True,
                timeout=20
            )
            
            bluetooth_ids = []
            for line in result.stdout.split('\n'):
                if ':' in line and len(line.strip()) > 0:
                    parts = line.strip().split('\t')
                    if len(parts) >= 2:
                        bt_mac = parts[0].strip()
                        bt_name = parts[1].strip() if len(parts) > 1 else bt_mac
                        if self.is_valid_mac(bt_mac):
                            bluetooth_ids.append(f"{bt_name}_{bt_mac}")
            
            return bluetooth_ids
            
        except Exception as e:
            logger.error(f"❌ Bluetooth scan error: {e}")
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
    
    def send_attendance_data(self, mac_addresses, bluetooth_ids):
        """Send attendance data to backend with retry logic"""
        payload = {
            "device_id": DEVICE_ID,
            "classroom_id": CLASSROOM_ID,
            "mac_addresses": mac_addresses,
            "bluetooth_ids": bluetooth_ids,
            "rfid_tag": None,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "api_key": API_KEY,
            "device_details": {
                mac: f"Device detected by {DEVICE_ID}" for mac in mac_addresses
            }
        }
        
        for attempt in range(MAX_RETRY_ATTEMPTS):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/api/attendance",
                    json=payload,
                    timeout=15
                )
                
                if response.status_code == 200:
                    result = response.json()
                    self.last_successful_scan = datetime.now()
                    self.failed_attempts = 0
                    logger.info(f"✅ Attendance data sent successfully: {result.get('message', 'Success')}")
                    
                    # Log detected students
                    if 'students_processed' in result:
                        for student in result['students_processed']:
                            logger.info(f"   👤 {student['name']} - {student['status']} ({student['method']})")
                    
                    return True
                else:
                    logger.warning(f"⚠️ Backend returned status {response.status_code}: {response.text}")
                    
            except Exception as e:
                logger.error(f"❌ Attempt {attempt + 1} failed: {e}")
                if attempt < MAX_RETRY_ATTEMPTS - 1:
                    time.sleep(RETRY_DELAY)
        
        self.failed_attempts += 1
        return False
    
    def perform_scan(self):
        """Perform one complete scan cycle"""
        self.scan_count += 1
        logger.info(f"🔄 Scan #{self.scan_count} - {datetime.now().strftime('%H:%M:%S')}")
        
        # Scan for devices
        logger.info("📡 Scanning WiFi devices...")
        mac_addresses = self.scan_wifi_devices()
        
        logger.info("🔵 Scanning Bluetooth devices...")
        bluetooth_ids = self.scan_bluetooth_devices()
        
        logger.info(f"📊 Found: {len(mac_addresses)} WiFi devices, {len(bluetooth_ids)} Bluetooth devices")
        
        # Send data to backend
        if mac_addresses or bluetooth_ids:
            logger.info("📤 Sending attendance data to backend...")
            success = self.send_attendance_data(mac_addresses, bluetooth_ids)
            if not success:
                logger.error("❌ Failed to send attendance data after all retries")
        else:
            logger.info("ℹ️ No devices detected in this scan")
    
    def connection_monitor(self):
        """Monitor backend connection health"""
        while self.running:
            if not self.check_backend_connection():
                self.failed_attempts += 1
                logger.error(f"❌ Connection check failed (attempt {self.failed_attempts})")
                
                if self.failed_attempts >= MAX_RETRY_ATTEMPTS:
                    logger.error("🚨 Too many failed connection attempts - restarting scanner...")
                    self.restart_scanner()
            
            time.sleep(CONNECTION_CHECK_INTERVAL)
    
    def restart_scanner(self):
        """Restart the scanner after connection issues"""
        logger.info("🔄 Restarting scanner...")
        self.failed_attempts = 0
        time.sleep(30)  # Wait before restarting
    
    def run(self):
        """Main scanner loop"""
        logger.info("🚀 Starting Smart Hybrid Attendance Scanner")
        logger.info(f"   Device ID: {DEVICE_ID}")
        logger.info(f"   Classroom: {CLASSROOM_ID}")
        logger.info(f"   Backend: {BACKEND_URL}")
        logger.info("="*50)
        
        # Initial connection check
        if not self.check_backend_connection():
            logger.error("❌ Cannot connect to backend - check network and backend status")
            return
        
        logger.info("✅ Backend connection successful")
        self.running = True
        
        # Start connection monitor in background
        monitor_thread = threading.Thread(target=self.connection_monitor)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        # Main scanning loop
        try:
            while self.running:
                self.perform_scan()
                
                # Wait for next scan
                for i in range(SCAN_INTERVAL):
                    if not self.running:
                        break
                    time.sleep(1)
                    
        except KeyboardInterrupt:
            logger.info("⏹️ Scanner stopped by user")
        except Exception as e:
            logger.error(f"❌ Scanner error: {e}")
        finally:
            self.running = False
            logger.info("🛑 Scanner stopped")
    
    def stop(self):
        """Stop the scanner"""
        self.running = False

def signal_handler(sig, frame):
    """Handle system signals for graceful shutdown"""
    logger.info('👋 Received stop signal - shutting down...')
    scanner.stop()
    sys.exit(0)

if __name__ == "__main__":
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    scanner = PersistentAttendanceScanner()
    
    print("🍓 Raspberry Pi Smart Attendance Scanner")
    print("=" * 40)
    print(f"Backend URL: {BACKEND_URL}")
    print(f"Device ID: {DEVICE_ID}")
    print(f"Classroom: {CLASSROOM_ID}")
    print("=" * 40)
    print("Press Ctrl+C to stop")
    print()
    
    scanner.run()