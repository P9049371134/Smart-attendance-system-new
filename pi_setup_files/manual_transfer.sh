#!/bin/bash

# Manual File Transfer Script for Himanshu's Pi
# Use this if automated transfer fails

PI_IP="100.73.20.56"
PI_USER="pi"

echo "📁 Manual Pi Setup Files Created!"
echo "=================================="
echo ""
echo "Files ready for transfer to your Pi at: $PI_IP"
echo ""
echo "Method 1: Use SCP (if you have SSH access)"
echo "scp pi_client_rfid_himanshu.py pi@$PI_IP:~/smart-attendance/"
echo "scp requirements.txt pi@$PI_IP:~/smart-attendance/"
echo "scp setup_guide.md pi@$PI_IP:~/smart-attendance/"
echo ""
echo "Method 2: Use USB drive"
echo "1. Copy files to USB drive:"
echo "   - pi_client_rfid_himanshu.py"
echo "   - requirements.txt" 
echo "   - setup_guide.md"
echo "2. Insert USB into Pi"
echo "3. Copy files: cp /media/pi/*/pi_*.py ~/smart-attendance/"
echo ""
echo "Method 3: Direct editing on Pi"
echo "1. SSH into Pi: ssh pi@$PI_IP"
echo "2. Create file: nano ~/smart-attendance/pi_client_rfid.py"
echo "3. Copy content from pi_client_rfid_himanshu.py"
echo ""
echo "After transfer, run on Pi:"
echo "cd ~/smart-attendance"
echo "sudo python3 pi_client_rfid_himanshu.py"