#!/bin/bash

# 🍓 Smart Attendance System - Raspberry Pi Quick Setup Script
# Run this script on your Raspberry Pi to set up everything automatically

echo "🚀 Smart Attendance System - Raspberry Pi Setup"
echo "================================================"

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Please run this script as root (use sudo)"
    echo "   sudo bash setup_pi.sh"
    exit 1
fi

# Update system
echo "📦 Updating system packages..."
apt update && apt upgrade -y

# Install required packages
echo "📦 Installing dependencies..."
apt install -y python3-pip python3-dev wireless-tools bluez bluez-tools git

# Install Python packages
echo "🐍 Installing Python packages..."
pip3 install RPi.GPIO mfrc522 requests

# Enable SPI
echo "⚙️ Enabling SPI interface..."
if ! grep -q "dtparam=spi=on" /boot/config.txt; then
    echo "dtparam=spi=on" >> /boot/config.txt
    echo "✅ SPI enabled (reboot required)"
    REBOOT_REQUIRED=true
else
    echo "✅ SPI already enabled"
fi

# Create project directory
echo "📁 Setting up project directory..."
mkdir -p /home/pi/smart-attendance
cd /home/pi/smart-attendance

# Get server IP from user
echo ""
echo "🌐 Network Configuration"
echo "Please enter your server's IP address:"
echo "   - Tailscale IP (recommended): Run 'tailscale ip -4' on your main computer"
echo "   - Local network IP: Find with 'ifconfig' (Mac/Linux) or 'ipconfig' (Windows)"
echo "   - Example Tailscale: 100.64.1.23"
echo "   - Example Local: 192.168.1.100"
read -p "Server IP: " SERVER_IP

if [ -z "$SERVER_IP" ]; then
    echo "❌ Server IP cannot be empty"
    exit 1
fi

# Get device configuration
echo ""
echo "🏷️ Device Configuration"
read -p "Device ID (e.g., PI_CLASSROOM_01): " DEVICE_ID
read -p "Classroom ID (e.g., ROOM_A_101): " CLASSROOM_ID

if [ -z "$DEVICE_ID" ]; then
    DEVICE_ID="PI_CLASSROOM_01"
fi

if [ -z "$CLASSROOM_ID" ]; then
    CLASSROOM_ID="ROOM_A_101"
fi

# Create configuration file
echo ""
echo "📝 Creating configuration file..."
cat > config.py << EOF
# Smart Attendance System Configuration
BACKEND_URL = "http://${SERVER_IP}:8000"
DEVICE_ID = "${DEVICE_ID}"
CLASSROOM_ID = "${CLASSROOM_ID}"
API_KEY = "your_device_api_key_here"  # Update this from admin dashboard
SCAN_INTERVAL = 10  # seconds
WIFI_INTERFACE = "wlan0"
EOF

echo "✅ Configuration saved to config.py"

# Create systemd service
echo "🔄 Creating auto-start service..."
cat > /etc/systemd/system/attendance-scanner.service << EOF
[Unit]
Description=Smart Attendance Scanner
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/home/pi/smart-attendance
ExecStart=/usr/bin/python3 /home/pi/smart-attendance/pi_client_rfid.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Set permissions
chown -R pi:pi /home/pi/smart-attendance
chmod +x /home/pi/smart-attendance/*.py

echo ""
echo "🎉 Setup Complete!"
echo ""
echo "📋 Next Steps:"
echo "1. Copy pi_client_rfid.py to /home/pi/smart-attendance/"
echo "2. Wire your RFID RC522 module according to the setup guide"
echo "3. Get API key from admin dashboard:"
echo "   - Login at: http://${SERVER_IP}:5174"
echo "   - Go to IoT Devices tab"
echo "   - Register device: ${DEVICE_ID}"
echo "   - Copy the API key to config.py"
echo "4. Test the scanner: sudo python3 pi_client_rfid.py"
echo "5. Enable auto-start: sudo systemctl enable attendance-scanner"
echo ""

if [ "$REBOOT_REQUIRED" = true ]; then
    echo "⚠️  REBOOT REQUIRED to enable SPI interface"
    echo "   Run: sudo reboot"
fi

echo "📖 Full setup guide: /home/pi/smart-attendance/RASPBERRY_PI_SETUP.md"
echo "🎯 Your server: http://${SERVER_IP}:5174"
EOF