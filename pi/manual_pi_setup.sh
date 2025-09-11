#!/bin/bash

# Manual Pi Setup - Step by Step
echo "🍓 Setting up Raspberry Pi for Smart Attendance System"
echo "======================================================="

PI_IP="100.73.20.56"
PI_USER="pruthviraj"
PI_PASSWORD="Password"

echo "📁 Step 1: Creating directory on Pi..."
sshpass -p "$PI_PASSWORD" ssh $PI_USER@$PI_IP "mkdir -p /home/pruthviraj/smart-attendance"

echo "📤 Step 2: Transferring files to Pi..."
sshpass -p "$PI_PASSWORD" scp smart_pi_scanner.py complete_pi_setup.sh pi_test_scanner.py pi_config.json $PI_USER@$PI_IP:/home/pruthviraj/smart-attendance/

echo "🔧 Step 3: Setting permissions..."
sshpass -p "$PI_PASSWORD" ssh $PI_USER@$PI_IP "cd /home/pruthviraj/smart-attendance && chmod +x *.sh *.py"

echo "🛠️ Step 4: Running setup script..."
sshpass -p "$PI_PASSWORD" ssh -t $PI_USER@$PI_IP "cd /home/pruthviraj/smart-attendance && echo '$PI_PASSWORD' | sudo -S ./complete_pi_setup.sh"

echo "✅ Setup complete!"