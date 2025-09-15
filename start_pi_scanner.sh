#!/bin/bash

# Script to start the Pi scanner for Himanshu's setup
# This script should be run on the Raspberry Pi

echo "🍓 Starting Smart Attendance Pi Scanner..."
echo "========================================"

# Check if we're on a Raspberry Pi
if ! grep -q "Raspberry Pi" /proc/device-tree/model 2>/dev/null; then
    echo "⚠️  Warning: This script is designed to run on a Raspberry Pi"
    echo "   You are running on: $(uname -m)"
    echo ""
fi

# Check if required tools are installed
echo "🔍 Checking required tools..."
for cmd in python3 iwlist hcitool arp nmap; do
    if ! command -v $cmd &> /dev/null; then
        echo "❌ $cmd is not installed"
        if [ "$cmd" = "iwlist" ] || [ "$cmd" = "hcitool" ]; then
            echo "   Install with: sudo apt install wireless-tools bluez"
        elif [ "$cmd" = "nmap" ]; then
            echo "   Install with: sudo apt install nmap"
        fi
        exit 1
    fi
done
echo "✅ All required tools are installed"

# Check if the scanner script exists
if [ ! -f "pi_scanner_for_himanshu.py" ]; then
    echo "❌ Pi scanner script not found!"
    echo "   Please make sure pi_scanner_for_himanshu.py is in the current directory"
    exit 1
fi

# Make the scanner script executable
chmod +x pi_scanner_for_himanshu.py

# Start the scanner
echo "🚀 Starting Pi scanner..."
echo "   Press Ctrl+C to stop"
echo ""

python3 pi_scanner_for_himanshu.py