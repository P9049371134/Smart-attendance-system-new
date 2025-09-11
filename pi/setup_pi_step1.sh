#!/bin/bash

# Step 1: Setup Raspberry Pi WiFi & Bluetooth Scanner
# This script sets up the basic Pi scanning functionality

echo "🍓 Setting up Raspberry Pi WiFi & Bluetooth Scanner"
echo "=================================================="

# Check if running on Pi
if ! grep -q "Raspberry Pi\|BCM" /proc/cpuinfo 2>/dev/null; then
    echo "⚠️  Warning: This doesn't appear to be a Raspberry Pi"
fi

# Update system
echo "📦 Updating system packages..."
sudo apt update

# Install required packages
echo "🔧 Installing WiFi and Bluetooth tools..."
sudo apt install -y wireless-tools bluez bluez-tools net-tools python3-pip

# Check if tools are installed
echo "🔍 Checking installed tools..."
TOOLS=("iwlist" "hcitool" "bluetoothctl" "arp")
for tool in "${TOOLS[@]}"; do
    if command -v $tool &> /dev/null; then
        echo "  ✅ $tool - installed"
    else
        echo "  ❌ $tool - missing"
    fi
done

# Enable Bluetooth service
echo "🔵 Starting Bluetooth service..."
sudo systemctl enable bluetooth
sudo systemctl start bluetooth

# Check Bluetooth status
echo "📱 Checking Bluetooth status..."
sudo hciconfig hci0 up
if sudo hciconfig | grep -q "UP RUNNING"; then
    echo "  ✅ Bluetooth is running"
else
    echo "  ⚠️  Bluetooth may not be properly configured"
fi

# Check WiFi interface
echo "📶 Checking WiFi interface..."
if iwconfig 2>/dev/null | grep -q "wlan0"; then
    echo "  ✅ WiFi interface wlan0 found"
elif iwconfig 2>/dev/null | grep -q "wlan1"; then
    echo "  ⚠️  WiFi interface is wlan1 (update script if needed)"
else
    echo "  ❌ No WiFi interface found"
fi

echo ""
echo "🎯 Setup Complete!"
echo ""
echo "Next steps:"
echo "1. Copy the pi_wifi_bluetooth_scanner.py to your Pi"
echo "2. Run: sudo python3 pi_wifi_bluetooth_scanner.py"
echo ""
echo "The scanner will:"
echo "  - Scan for WiFi networks (Priority 1)"
echo "  - Scan for Bluetooth devices (Priority 2)"
echo "  - Look specifically for MAC: 60:ff:9e:3c:dd:28"
echo "  - Show real-time detection results"