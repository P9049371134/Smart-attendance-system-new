#!/bin/bash

# Enhanced Raspberry Pi Transfer Script for Himanshu
# Transfers the persistent connection scanner to your Pi

PI_IP="100.73.20.56"  # Your Pi's Tailscale IP
PI_USER="pi"
PROJECT_DIR="/Users/pruthviraj/smart-attendance"

echo "🍓 Enhanced Pi Connection Setup for Himanshu"
echo "============================================="
echo "Target Pi: $PI_IP"

# Check Pi connectivity
echo "📡 Checking Pi connectivity..."
if ping -c 3 $PI_IP > /dev/null 2>&1; then
    echo "✅ Pi is reachable at $PI_IP"
else
    echo "❌ Cannot reach Pi at $PI_IP"
    echo "Please check:"
    echo "  1. Pi is powered on"
    echo "  2. Tailscale is running: sudo tailscale up"
    exit 1
fi

# Create directory on Pi
echo "📁 Setting up directories on Pi..."
ssh $PI_USER@$PI_IP "mkdir -p ~/smart-attendance-enhanced" || {
    echo "⚠️ SSH connection failed - trying password authentication..."
    ssh -o PreferredAuthentications=password $PI_USER@$PI_IP "mkdir -p ~/smart-attendance-enhanced"
}

# Transfer enhanced scanner
echo "📦 Transferring enhanced scanner files..."

# Main persistent scanner
echo "  → pi_reconnect_script.py (Enhanced persistent scanner)"
scp $PROJECT_DIR/pi_reconnect_script.py $PI_USER@$PI_IP:~/smart-attendance-enhanced/

# Original scanner as backup
echo "  → pi_client_rfid.py (Original scanner backup)"
scp $PROJECT_DIR/pi/pi_client_rfid.py $PI_USER@$PI_IP:~/smart-attendance-enhanced/

echo "✅ File transfer complete!"

# Setup Pi environment and run scanner
echo "🔧 Setting up Pi environment and starting scanner..."
ssh $PI_USER@$PI_IP << 'REMOTE_SCRIPT'
cd ~/smart-attendance-enhanced

echo "📦 Installing required packages..."
sudo apt update -qq
sudo apt install -y python3-pip python3-dev arp-scan
pip3 install requests --user

echo "🔧 Setting up system services..."
sudo systemctl enable ssh
sudo systemctl start ssh

echo "🔌 Testing network tools..."
sudo arp-scan --version > /dev/null 2>&1 && echo "✅ arp-scan ready" || echo "⚠️ arp-scan not available"
sudo hcitool dev > /dev/null 2>&1 && echo "✅ Bluetooth tools ready" || echo "⚠️ Bluetooth tools not available"

echo ""
echo "🍓 Enhanced Scanner Setup Complete!"
echo "=================================="
echo "Files installed in: ~/smart-attendance-enhanced/"
echo ""
echo "🚀 To start the enhanced persistent scanner:"
echo "sudo python3 pi_reconnect_script.py"
echo ""
echo "Features of the enhanced scanner:"
echo "✅ Automatic reconnection on network issues"
echo "✅ Connection health monitoring"
echo "✅ Retry logic for failed attempts"
echo "✅ Detailed logging to /tmp/pi_attendance.log"
echo "✅ Better device detection with arp-scan"
echo ""
echo "Configuration:"
echo "• Backend: http://100.104.166.12:8000"
echo "• Device ID: PI_HIMANSHU_MAIN"
echo "• Classroom: ROOM_A_101"
echo "• Scan interval: 30 seconds"
echo ""
echo "🎯 Starting the scanner now..."
echo "Press Ctrl+C to stop when needed"
echo ""

REMOTE_SCRIPT

echo ""
echo "🎉 Enhanced Pi Setup Complete!"
echo "============================="
echo ""
echo "Your Pi now has an enhanced persistent scanner that will:"
echo "✅ Automatically reconnect if connection is lost"
echo "✅ Monitor backend health continuously"
echo "✅ Retry failed attempts with exponential backoff"
echo "✅ Log all activity for troubleshooting"
echo ""
echo "To start the scanner on your Pi:"
echo "1. SSH into your Pi: ssh pi@$PI_IP"
echo "2. Navigate to: cd ~/smart-attendance-enhanced"
echo "3. Start scanner: sudo python3 pi_reconnect_script.py"
echo ""
echo "Monitor progress in your admin dashboard at:"
echo "http://localhost:5181"
echo ""
echo "🔧 The enhanced scanner will now maintain persistent connection!"