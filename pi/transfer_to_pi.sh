#!/bin/bash

# Transfer Real-Time Scanner to Raspberry Pi
# This script copies the Pi scanner to your Raspberry Pi via Tailscale or local network

echo "🍓 Transferring Real-Time Scanner to Raspberry Pi"
echo "================================================="

# Check if Pi IP is provided
if [ -z "$1" ]; then
    echo "❌ Please provide your Raspberry Pi's IP address"
    echo ""
    echo "Usage: ./transfer_to_pi.sh PI_IP_ADDRESS"
    echo ""
    echo "To find your Pi's IP:"
    echo "  Tailscale: ssh pruthviraj@pi_tailscale_ip, then run: tailscale ip -4"
    echo "  Local: Check your router's device list or use: nmap -sn 192.168.1.0/24"
    echo ""
    exit 1
fi

PI_IP=$1
PI_USER="pruthviraj"

echo "Target Pi: $PI_IP"
echo "User: $PI_USER"
echo ""

# Check if Pi is reachable
echo "🔍 Testing connection to Pi..."
if ping -c 1 -W 1 $PI_IP > /dev/null 2>&1; then
    echo "✅ Pi is reachable at $PI_IP"
else
    echo "❌ Cannot reach Pi at $PI_IP"
    echo "   Check if the IP is correct and Pi is powered on"
    exit 1
fi

# Get your Mac's IP for Pi configuration
echo ""
echo "🌐 Detecting your Mac's IP addresses..."

# Try Tailscale IP first
if command -v tailscale > /dev/null 2>&1; then
    TAILSCALE_IP=$(tailscale ip -4 2>/dev/null)
    if [ -n "$TAILSCALE_IP" ]; then
        MAC_IP=$TAILSCALE_IP
        echo "✅ Using Tailscale IP: $MAC_IP"
        BACKEND_URL="http://$MAC_IP:8000"
    fi
fi

# If no Tailscale, use local IP
if [ -z "$MAC_IP" ]; then
    LOCAL_IP=$(ifconfig | grep "inet " | grep -v 127.0.0.1 | head -1 | awk '{print $2}')
    if [ -n "$LOCAL_IP" ]; then
        MAC_IP=$LOCAL_IP
        echo "✅ Using Local IP: $MAC_IP"
        BACKEND_URL="http://$MAC_IP:8000"
    else
        echo "❌ Could not determine your Mac's IP address"
        exit 1
    fi
fi

# Create temporary configured version of the scanner
echo ""
echo "⚙️ Configuring scanner for your setup..."
cp pi_realtime_scanner.py pi_realtime_scanner_configured.py

# Update the configuration in the file
sed -i '' "s|BACKEND_URL = \"http://100.x.x.x:8000\"|BACKEND_URL = \"$BACKEND_URL\"|g" pi_realtime_scanner_configured.py
sed -i '' "s|# BACKEND_URL = \"http://192.168.1.x:8000\"|# BACKEND_URL = \"$BACKEND_URL\"|g" pi_realtime_scanner_configured.py

echo "✅ Scanner configured with backend: $BACKEND_URL"

# Transfer files to Pi
echo ""
echo "📁 Transferring files to Pi..."

# Create directory on Pi
ssh $PI_USER@$PI_IP "mkdir -p /home/pruthviraj/smart-attendance"

# Copy the configured scanner
scp pi_realtime_scanner_configured.py $PI_USER@$PI_IP:/home/pruthviraj/smart-attendance/pi_realtime_scanner.py

# Copy other useful files
scp pi_client_rfid.py $PI_USER@$PI_IP:/home/pruthviraj/smart-attendance/
scp setup_pruthviraj_pi.sh $PI_USER@$PI_IP:/home/pruthviraj/smart-attendance/

echo "✅ Files transferred successfully"

# Clean up temporary file
rm pi_realtime_scanner_configured.py

# Install dependencies on Pi
echo ""
echo "📦 Installing dependencies on Pi..."
ssh $PI_USER@$PI_IP "cd /home/pruthviraj/smart-attendance && sudo apt update && sudo apt install -y wireless-tools bluez bluez-tools python3-pip && pip3 install requests"

echo "✅ Dependencies installed"

# Make files executable
ssh $PI_USER@$PI_IP "chmod +x /home/pruthviraj/smart-attendance/*.py"
ssh $PI_USER@$PI_IP "chmod +x /home/pruthviraj/smart-attendance/*.sh"

echo ""
echo "🎉 Setup Complete!"
echo ""
echo "📋 Next Steps:"
echo "1. SSH to your Pi:"
echo "   ssh $PI_USER@$PI_IP"
echo ""
echo "2. Run the real-time scanner:"
echo "   cd /home/pruthviraj/smart-attendance"
echo "   sudo python3 pi_realtime_scanner.py"
echo ""
echo "3. The scanner will:"
echo "   - Scan for WiFi networks and devices"
echo "   - Scan for Bluetooth devices"
echo "   - Scan local network devices"
echo "   - Send data to: $BACKEND_URL"
echo ""
echo "4. Watch the Live Pi Scanner Output on your web dashboard!"
echo "   http://localhost:5176 > Admin Dashboard > Attendance Tab"
echo ""
echo "🎯 To detect Himanshu's device (60:ff:9e:3c:dd:28):"
echo "   Make sure his device is connected to the same WiFi network"
echo "   or has Bluetooth enabled and discoverable"