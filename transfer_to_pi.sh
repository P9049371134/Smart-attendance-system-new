#!/bin/bash

# Auto-transfer script for Raspberry Pi
echo "📦 Transferring Smart Attendance files to Raspberry Pi..."

# Get Pi IP address from user
read -p "Enter your Raspberry Pi IP address (e.g., 192.168.1.100): " PI_IP

if [ -z "$PI_IP" ]; then
    echo "❌ No IP address provided"
    exit 1
fi

echo "🔄 Transferring files to pi@$PI_IP..."

# Create directory on Pi and transfer files
ssh pi@$PI_IP "mkdir -p ~/smart-attendance"

# Transfer key files
scp pi_client_rfid.py pi@$PI_IP:~/smart-attendance/
scp pi_auto_startup.sh pi@$PI_IP:~/smart-attendance/
scp pi_setup_automation.sh pi@$PI_IP:~/smart-attendance/
scp smart-attendance.service pi@$PI_IP:~/smart-attendance/

echo "✅ Files transferred successfully!"
echo ""
echo "🍓 Next steps on your Raspberry Pi:"
echo "1. SSH to Pi: ssh pi@$PI_IP"
echo "2. Run setup: cd ~/smart-attendance && sudo bash pi_setup_automation.sh"
echo "3. Reboot Pi: sudo reboot"
echo "4. Pi will auto-connect to your website!"
