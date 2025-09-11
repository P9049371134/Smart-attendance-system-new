#!/bin/bash

# Smart Attendance - Raspberry Pi Auto-Setup Script
# Run this ONCE on your Pi to setup complete automation
# After this, your Pi will auto-connect to website forever!

echo "🍓 Smart Attendance - Raspberry Pi Auto-Setup"
echo "=============================================="
echo "This will setup your Pi for complete automation"
echo "After setup, your Pi will:"
echo "  ✅ Auto-start on boot"
echo "  ✅ Auto-connect to website" 
echo "  ✅ Auto-restart if crashes"
echo "  ✅ Work 24/7 without intervention"
echo ""

# Configuration
PI_USER="pi"
INSTALL_DIR="/home/$PI_USER/smart-attendance"
SERVICE_NAME="smart-attendance"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    print_error "Please run as root: sudo $0"
    exit 1
fi

# Function to install dependencies
install_dependencies() {
    print_status "Installing required packages..."
    
    apt-get update -y
    apt-get install -y \
        python3 \
        python3-pip \
        python3-venv \
        curl \
        wget \
        git \
        bluetooth \
        bluez \
        net-tools \
        wireless-tools \
        arp-scan \
        nmap \
        systemd
    
    # Install Python packages
    pip3 install requests python-dotenv
    
    print_success "Dependencies installed"
}

# Function to setup project directory
setup_directory() {
    print_status "Setting up project directory..."
    
    # Create directory if it doesn't exist
    mkdir -p "$INSTALL_DIR"
    
    # Set ownership
    chown -R "$PI_USER:$PI_USER" "$INSTALL_DIR"
    
    # Set permissions
    chmod -R 755 "$INSTALL_DIR"
    
    print_success "Directory setup complete: $INSTALL_DIR"
}

# Function to create the scanner script
create_scanner_script() {
    print_status "Creating auto-connecting scanner script..."
    
    cat > "$INSTALL_DIR/pi_client_rfid.py" << 'EOF'
#!/usr/bin/env python3
"""
Smart Attendance Pi Scanner - Auto-Connecting Version
Automatically connects to deployed website without manual configuration
"""

import subprocess
import requests
import json
import time
import os
import sys
from datetime import datetime

class AutoAttendanceScanner:
    def __init__(self):
        # Auto-detect website URL (will be updated by deployment)
        self.backend_urls = [
            "https://smart-attendance-system.onrender.com",
            "https://smart-attendance-pruthviraj.onrender.com", 
            "http://127.0.0.1:8000",  # Fallback for local testing
        ]
        
        self.device_id = "PI_AUTO_HIMANSHU"
        self.classroom_id = "ROOM_A_101"
        self.api_key = "auto-generated-key"
        self.backend_url = None
        
        # Auto-detect backend
        self.find_backend()
    
    def find_backend(self):
        """Auto-find working backend URL"""
        print("🔍 Auto-detecting backend URL...")
        
        for url in self.backend_urls:
            try:
                response = requests.get(f"{url}/", timeout=10)
                if response.status_code == 200:
                    self.backend_url = url
                    print(f"✅ Found backend: {url}")
                    return
            except:
                continue
        
        print("❌ No backend found, using default")
        self.backend_url = self.backend_urls[0]
    
    def scan_wifi_devices(self):
        """Scan for WiFi devices using arp-scan"""
        try:
            # Try arp-scan first (most reliable)
            result = subprocess.run(['sudo', 'arp-scan', '-l'], 
                                  capture_output=True, text=True, timeout=10)
            
            devices = []
            for line in result.stdout.split('\n'):
                if ':' in line and len(line.split()) >= 2:
                    parts = line.split()
                    mac = parts[1]
                    if self.is_valid_mac(mac):
                        devices.append(mac.lower())
            
            return devices
        except:
            return []
    
    def scan_bluetooth_devices(self):
        """Scan for Bluetooth devices"""
        try:
            # Enable Bluetooth if needed
            subprocess.run(['sudo', 'systemctl', 'start', 'bluetooth'], 
                         capture_output=True, timeout=5)
            
            # Scan for devices
            result = subprocess.run(['sudo', 'hcitool', 'scan'], 
                                  capture_output=True, text=True, timeout=15)
            
            devices = []
            for line in result.stdout.split('\n'):
                if ':' in line and len(line.split()) >= 2:
                    parts = line.split('\t')
                    if len(parts) >= 2:
                        mac = parts[0].strip()
                        name = parts[1].strip() if len(parts) > 1 else "Unknown"
                        if self.is_valid_mac(mac):
                            devices.append(f"{name}_{mac.lower()}")
            
            return devices
        except:
            return []
    
    def is_valid_mac(self, mac):
        """Check if MAC address is valid"""
        return len(mac.split(':')) == 6 and len(mac) == 17
    
    def send_detection(self, mac_addresses, bluetooth_ids):
        """Send detection data to backend"""
        try:
            detection_data = {
                "device_id": self.device_id,
                "classroom_id": self.classroom_id,
                "mac_addresses": mac_addresses,
                "bluetooth_ids": bluetooth_ids,
                "rfid_tag": None,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
            
            response = requests.post(
                f"{self.backend_url}/attendance/process-detection",
                json=detection_data,
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Detection sent: {result.get('message', 'Success')}")
                if result.get('students_detected'):
                    students = [s['name'] for s in result['students_detected']]
                    print(f"👤 Students detected: {', '.join(students)}")
                return True
            else:
                print(f"⚠️ Backend response: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Send error: {e}")
            return False
    
    def run_continuous_scan(self):
        """Run continuous scanning"""
        print(f"🚀 Starting Smart Attendance Scanner")
        print(f"🌐 Backend: {self.backend_url}")
        print(f"🆔 Device: {self.device_id}")
        print(f"🏫 Classroom: {self.classroom_id}")
        print("=" * 50)
        
        scan_count = 0
        
        while True:
            try:
                scan_count += 1
                print(f"\n📡 Scan #{scan_count} - {datetime.now().strftime('%H:%M:%S')}")
                
                # Scan devices
                mac_addresses = self.scan_wifi_devices()
                bluetooth_ids = self.scan_bluetooth_devices()
                
                print(f"📱 WiFi devices found: {len(mac_addresses)}")
                print(f"🔵 Bluetooth devices found: {len(bluetooth_ids)}")
                
                # Send to backend if devices found
                if mac_addresses or bluetooth_ids:
                    self.send_detection(mac_addresses, bluetooth_ids)
                else:
                    print("😴 No devices detected")
                
                # Wait before next scan
                time.sleep(30)  # Scan every 30 seconds
                
            except KeyboardInterrupt:
                print("\n🛑 Scanner stopped by user")
                break
            except Exception as e:
                print(f"❌ Scan error: {e}")
                time.sleep(10)  # Wait before retry

if __name__ == "__main__":
    scanner = AutoAttendanceScanner()
    scanner.run_continuous_scan()
EOF

    # Make executable
    chmod +x "$INSTALL_DIR/pi_client_rfid.py"
    chown "$PI_USER:$PI_USER" "$INSTALL_DIR/pi_client_rfid.py"
    
    print_success "Scanner script created"
}

# Function to setup systemd service
setup_systemd_service() {
    print_status "Setting up systemd service for auto-startup..."
    
    # Copy service file to systemd directory
    cp "/home/$PI_USER/smart-attendance/smart-attendance.service" "/etc/systemd/system/"
    
    # Reload systemd
    systemctl daemon-reload
    
    # Enable service to start on boot
    systemctl enable "$SERVICE_NAME"
    
    print_success "Systemd service configured"
}

# Function to setup auto-startup script
setup_auto_startup() {
    print_status "Setting up auto-startup script..."
    
    # Make startup script executable
    chmod +x "$INSTALL_DIR/pi_auto_startup.sh"
    chown "$PI_USER:$PI_USER" "$INSTALL_DIR/pi_auto_startup.sh"
    
    print_success "Auto-startup script ready"
}

# Function to test the setup
test_setup() {
    print_status "Testing the setup..."
    
    # Test if service can start
    systemctl start "$SERVICE_NAME"
    sleep 5
    
    if systemctl is-active --quiet "$SERVICE_NAME"; then
        print_success "Service is running!"
    else
        print_warning "Service may have issues, check logs with: journalctl -u $SERVICE_NAME"
    fi
    
    # Show status
    systemctl status "$SERVICE_NAME" --no-pager
}

# Main setup function
main() {
    print_status "Starting Raspberry Pi Auto-Setup..."
    
    # Check internet connection
    if ! ping -c 1 google.com &> /dev/null; then
        print_error "No internet connection. Please connect to internet first."
        exit 1
    fi
    
    # Install dependencies
    install_dependencies
    
    # Setup directory
    setup_directory
    
    # Create scanner script
    create_scanner_script
    
    # Setup auto-startup
    setup_auto_startup
    
    # Setup systemd service
    setup_systemd_service
    
    # Test setup
    test_setup
    
    print_success "🎉 Setup Complete!"
    echo ""
    echo "=" * 50
    echo -e "${GREEN}✅ Your Raspberry Pi is now fully automated!${NC}"
    echo ""
    echo "What happens now:"
    echo "  🔄 Pi will auto-start scanner on boot"
    echo "  🌐 Auto-connect to your website"
    echo "  🔄 Auto-restart if anything crashes"  
    echo "  📊 Send attendance data automatically"
    echo ""
    echo "Commands to manage:"
    echo "  📊 Check status: sudo systemctl status smart-attendance"
    echo "  📝 View logs: sudo journalctl -u smart-attendance -f"
    echo "  🛑 Stop service: sudo systemctl stop smart-attendance"
    echo "  🚀 Start service: sudo systemctl start smart-attendance"
    echo ""
    echo -e "${BLUE}🔄 Reboot your Pi to test auto-startup: sudo reboot${NC}"
    echo ""
    print_success "Your Pi will now work 24/7 without any manual intervention!"
}

# Run main function
main