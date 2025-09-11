#!/bin/bash

# Smart Attendance System - Setup Script for Pruthviraj's Pi
# Customized for username: pruthviraj, Tailscale network

echo "🍓 Smart Attendance System - Raspberry Pi Setup"
echo "==============================================="
echo "Username: pruthviraj"
echo "Network: Tailscale"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Please run this script as root (use sudo)"
    echo "   sudo bash setup_pruthviraj_pi.sh"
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
mkdir -p /home/pruthviraj/smart-attendance
cd /home/pruthviraj/smart-attendance

# Get Mac's Tailscale IP
echo ""
echo "🌐 Network Configuration"
echo "Please enter your Mac's Tailscale IP address:"
echo "   - Run this on your Mac: tailscale ip -4"
echo "   - Should start with 100.x.x.x"
echo "   - Example: 100.64.1.23"
read -p "Mac's Tailscale IP: " SERVER_IP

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
WorkingDirectory=/home/pruthviraj/smart-attendance
ExecStart=/usr/bin/python3 /home/pruthviraj/smart-attendance/pi_client_rfid.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Set permissions
chown -R pruthviraj:pruthviraj /home/pruthviraj/smart-attendance
chmod +x /home/pruthviraj/smart-attendance/*.py

echo ""
echo "🎉 Setup Complete!"
echo ""
echo "📋 Next Steps:"
echo "1. Wire your RFID RC522 module according to the setup guide"
echo "2. Get API key from admin dashboard:"
echo "   - Login at: http://${SERVER_IP}:5174"
echo "   - Email: pruthvirajpedgaonkar039@gmail.com"
echo "   - Go to IoT Devices tab → Register device: ${DEVICE_ID}"
echo "   - Copy the API key to config.py"
echo "3. Test the scanner: sudo python3 pi_client_rfid.py"
echo "4. Enable auto-start: sudo systemctl enable attendance-scanner"
echo ""

if [ "$REBOOT_REQUIRED" = true ]; then
    echo "⚠️  REBOOT REQUIRED to enable SPI interface"
    echo "   Run: sudo reboot"
fi

echo "📖 Full setup guide: /home/pruthviraj/smart-attendance/RASPBERRY_PI_SETUP.md"
echo "🎯 Admin dashboard: http://${SERVER_IP}:5174"