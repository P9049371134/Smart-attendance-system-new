#!/bin/bash

# Script to copy files to Raspberry Pi
# Usage: ./copy_to_pi.sh <pi_ip_address>

if [ $# -eq 0 ]; then
    echo "Usage: ./copy_to_pi.sh <raspberry_pi_ip>"
    echo "Example: ./copy_to_pi.sh 192.168.1.50"
    exit 1
fi

PI_IP=$1
PI_USER="pi"

echo "🚀 Copying Smart Attendance files to Raspberry Pi"
echo "Pi IP: $PI_IP"
echo ""

# Create directory on Pi
echo "📁 Creating directory on Pi..."
ssh ${PI_USER}@${PI_IP} "mkdir -p ~/smart-attendance"

# Copy files
echo "📋 Copying Python client..."
scp pi_client_rfid.py ${PI_USER}@${PI_IP}:~/smart-attendance/

echo "📋 Copying setup script..."
scp setup_pi.sh ${PI_USER}@${PI_IP}:~/smart-attendance/

echo "📋 Copying setup guide..."
scp RASPBERRY_PI_SETUP.md ${PI_USER}@${PI_IP}:~/smart-attendance/

echo ""
echo "✅ Files copied successfully!"
echo ""
echo "📋 Next steps on your Raspberry Pi:"
echo "1. SSH to your Pi: ssh ${PI_USER}@${PI_IP}"
echo "2. Run setup: cd ~/smart-attendance && sudo bash setup_pi.sh"
echo "3. Follow the setup guide for RFID wiring"
echo ""