#!/bin/bash

# Complete Raspberry Pi Setup for Smart Attendance System
# ======================================================
# This script configures a Raspberry Pi for comprehensive device scanning
# Features: WiFi scanning, Bluetooth scanning, Network scanning, Auto-start service

echo "🍓 Smart Attendance Pi Setup"
echo "============================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Please run this script as root (use sudo)"
    echo "   sudo ./complete_pi_setup.sh"
    exit 1
fi

echo "✅ Running as root - proceeding with setup"
echo ""

# Update system
echo "📦 Updating system packages..."
apt update -y
apt upgrade -y

echo "✅ System updated"
echo ""

# Install required packages
echo "📦 Installing required packages..."

# Core networking and scanning tools
apt install -y wireless-tools
apt install -y wpasupplicant
apt install -y net-tools
apt install -y nmap
apt install -y iw

# Bluetooth tools
apt install -y bluez
apt install -y bluez-tools
apt install -y bluetooth

# Python and development tools
apt install -y python3
apt install -y python3-pip
apt install -y python3-dev
apt install -y git

echo "✅ Required packages installed"
echo ""

# Install Python dependencies
echo "🐍 Installing Python dependencies..."
pip3 install requests
pip3 install python-dateutil

echo "✅ Python dependencies installed"
echo ""

# Configure Bluetooth
echo "🔵 Configuring Bluetooth..."

# Enable Bluetooth service
systemctl enable bluetooth
systemctl start bluetooth

# Configure Bluetooth to be discoverable
hciconfig hci0 up
hciconfig hci0 piscan

# Add user to bluetooth group
usermod -a -G bluetooth pruthviraj

echo "✅ Bluetooth configured"
echo ""

# Configure WiFi interface
echo "📡 Configuring WiFi interface..."

# Ensure WiFi interface is up
ifconfig wlan0 up

# Enable monitor mode capabilities (if supported)
iw phy phy0 interface add mon0 type monitor 2>/dev/null || echo "Monitor mode not supported, using regular mode"

echo "✅ WiFi interface configured"
echo ""

# Create scanner directory
echo "📁 Creating scanner directory..."
mkdir -p /home/pruthviraj/smart-attendance
chown pruthviraj:pruthviraj /home/pruthviraj/smart-attendance

echo "✅ Scanner directory created"
echo ""

# Create systemd service for auto-start
echo "⚙️ Creating systemd service..."

cat > /etc/systemd/system/smart-attendance-scanner.service << 'EOF'
[Unit]
Description=Smart Attendance Pi Scanner
After=network.target bluetooth.target
Wants=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/home/pruthviraj/smart-attendance
ExecStart=/usr/bin/python3 /home/pruthviraj/smart-attendance/smart_pi_scanner.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

# Environment variables
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
EOF

# Enable the service (but don't start it yet)
systemctl daemon-reload
systemctl enable smart-attendance-scanner.service

echo "✅ Systemd service created and enabled"
echo ""

# Create log rotation configuration
echo "📝 Configuring log rotation..."

cat > /etc/logrotate.d/smart-attendance << 'EOF'
/tmp/pi_scanner.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
}
EOF

echo "✅ Log rotation configured"
echo ""

# Create scanner control scripts
echo "🔧 Creating control scripts..."

# Start script
cat > /home/pruthviraj/smart-attendance/start_scanner.sh << 'EOF'
#!/bin/bash
echo "🍓 Starting Smart Attendance Scanner..."
sudo systemctl start smart-attendance-scanner.service
echo "✅ Scanner started"
echo ""
echo "📊 To view logs:"
echo "   sudo journalctl -u smart-attendance-scanner.service -f"
EOF

# Stop script
cat > /home/pruthviraj/smart-attendance/stop_scanner.sh << 'EOF'
#!/bin/bash
echo "🛑 Stopping Smart Attendance Scanner..."
sudo systemctl stop smart-attendance-scanner.service
echo "✅ Scanner stopped"
EOF

# Status script
cat > /home/pruthviraj/smart-attendance/status_scanner.sh << 'EOF'
#!/bin/bash
echo "📊 Smart Attendance Scanner Status"
echo "================================="
sudo systemctl status smart-attendance-scanner.service --no-pager
echo ""
echo "📝 Recent logs:"
sudo journalctl -u smart-attendance-scanner.service --no-pager -n 20
EOF

# Test script
cat > /home/pruthviraj/smart-attendance/test_scanner.sh << 'EOF'
#!/bin/bash
echo "🧪 Testing Smart Attendance Scanner..."
echo "====================================="
cd /home/pruthviraj/smart-attendance
sudo python3 smart_pi_scanner.py
EOF

# Make scripts executable
chmod +x /home/pruthviraj/smart-attendance/*.sh
chown pruthviraj:pruthviraj /home/pruthviraj/smart-attendance/*.sh

echo "✅ Control scripts created"
echo ""

# Configure network permissions
echo "🔒 Configuring permissions..."

# Allow pruthviraj to run network commands without password
cat > /etc/sudoers.d/smart-attendance << 'EOF'
pruthviraj ALL=(ALL) NOPASSWD: /sbin/iwlist
pruthviraj ALL=(ALL) NOPASSWD: /usr/bin/hcitool
pruthviraj ALL=(ALL) NOPASSWD: /sbin/hciconfig
pruthviraj ALL=(ALL) NOPASSWD: /usr/bin/nmap
pruthviraj ALL=(ALL) NOPASSWD: /bin/systemctl start smart-attendance-scanner.service
pruthviraj ALL=(ALL) NOPASSWD: /bin/systemctl stop smart-attendance-scanner.service
pruthviraj ALL=(ALL) NOPASSWD: /bin/systemctl restart smart-attendance-scanner.service
pruthviraj ALL=(ALL) NOPASSWD: /bin/systemctl status smart-attendance-scanner.service
EOF

echo "✅ Permissions configured"
echo ""

# Create configuration file
echo "⚙️ Creating configuration file..."

cat > /home/pruthviraj/smart-attendance/config.txt << 'EOF'
# Smart Attendance Scanner Configuration
# ====================================

# Backend Configuration
BACKEND_URL=http://100.104.166.12:8000
# BACKEND_URL=http://192.168.1.100:8000  # Local network fallback

# Device Configuration
DEVICE_ID=raspberrypi_classroom_1
CLASSROOM_ID=CS101
API_KEY=pi_scanner_001

# Scan Configuration
SCAN_INTERVAL=30  # seconds
WIFI_INTERFACE=wlan0
BLUETOOTH_INTERFACE=hci0

# Target Devices (Himanshu's devices)
TARGET_MAC_1=60:ff:9e:3c:dd:28
TARGET_NAME_1=Himanshu's Laptop
TARGET_STUDENT_1=dandekarhimanshu2006@gmail.com

TARGET_MAC_2=60:ff:9e:3c:dd:29
TARGET_NAME_2=Himanshu's Laptop Bluetooth
TARGET_STUDENT_2=dandekarhimanshu2006@gmail.com
EOF

chown pruthviraj:pruthviraj /home/pruthviraj/smart-attendance/config.txt

echo "✅ Configuration file created"
echo ""

# Test hardware capabilities
echo "🔍 Testing hardware capabilities..."

echo "WiFi Interface:"
iwconfig wlan0 2>/dev/null || echo "  ❌ WiFi interface not available"

echo ""
echo "Bluetooth Interface:"
hciconfig hci0 2>/dev/null || echo "  ❌ Bluetooth interface not available"

echo ""
echo "Network Tools:"
which nmap > /dev/null && echo "  ✅ nmap available" || echo "  ❌ nmap not available"
which iwlist > /dev/null && echo "  ✅ iwlist available" || echo "  ❌ iwlist not available"
which hcitool > /dev/null && echo "  ✅ hcitool available" || echo "  ❌ hcitool not available"

echo ""

# Display next steps
echo "🎉 Setup Complete!"
echo "=================="
echo ""
echo "📋 Next Steps:"
echo ""
echo "1. Copy the smart_pi_scanner.py file to:"
echo "   /home/pruthviraj/smart-attendance/"
echo ""
echo "2. Test the scanner manually:"
echo "   cd /home/pruthviraj/smart-attendance"
echo "   ./test_scanner.sh"
echo ""
echo "3. Start the scanner service:"
echo "   ./start_scanner.sh"
echo ""
echo "4. Monitor scanner logs:"
echo "   sudo journalctl -u smart-attendance-scanner.service -f"
echo ""
echo "5. Control the scanner:"
echo "   ./start_scanner.sh    # Start scanner"
echo "   ./stop_scanner.sh     # Stop scanner"
echo "   ./status_scanner.sh   # Check status"
echo ""
echo "🎯 Target Device Configuration:"
echo "   Himanshu's Laptop: 60:ff:9e:3c:dd:28"
echo "   Backend URL: http://100.104.166.12:8000"
echo ""
echo "📊 The scanner will:"
echo "   • Scan WiFi networks and devices every 30 seconds"
echo "   • Scan Bluetooth devices in range"
echo "   • Scan local network devices"
echo "   • Send detection data to the backend"
echo "   • Automatically mark attendance for registered students"
echo ""
echo "✅ Your Raspberry Pi is now ready for Smart Attendance!"