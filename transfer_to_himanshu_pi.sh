#!/bin/bash

# Transfer Smart Attendance Scanner to Himanshu's Raspberry Pi
# Configured for Tailscale network: 100.73.20.56

PI_IP="100.73.20.56"  # Your Pi's Tailscale IP
PI_USER="pi"
PROJECT_DIR="/Users/pruthviraj/smart-attendance"

echo "🍓 Transferring Smart Attendance Scanner to Himanshu's Pi"
echo "Target Pi: $PI_IP"
echo "=========================================================="

# Check if Pi is reachable
echo "📡 Checking Pi connectivity..."
if ping -c 3 $PI_IP > /dev/null 2>&1; then
    echo "✅ Pi is reachable at $PI_IP"
else
    echo "❌ Cannot reach Pi at $PI_IP"
    echo "Make sure:"
    echo "  1. Pi is powered on and connected to network"
    echo "  2. Tailscale is running on Pi: sudo tailscale up"
    echo "  3. Pi IP is correct: $PI_IP"
    exit 1
fi

# Create directory on Pi
echo "📁 Creating directory on Pi..."
ssh $PI_USER@$PI_IP "mkdir -p ~/smart-attendance" 2>/dev/null || {
    echo "⚠️  SSH connection failed. Trying password authentication..."
    echo "Please enter Pi password when prompted (default: raspberry)"
    ssh -o PreferredAuthentications=password $PI_USER@$PI_IP "mkdir -p ~/smart-attendance" || {
        echo "❌ Cannot connect to Pi via SSH"
        echo "Please check:"
        echo "  1. SSH is enabled on Pi: sudo systemctl enable ssh"
        echo "  2. Pi user credentials are correct"
        echo "  3. Pi is accessible over Tailscale network"
        exit 1
    }
}

echo "✅ Directory created on Pi"

# Transfer scanner files
echo "📦 Transferring scanner files..."

# Main scanner with your configuration
echo "  → pi_client_rfid.py (configured for your setup)"
scp $PROJECT_DIR/pi/pi_client_rfid.py $PI_USER@$PI_IP:~/smart-attendance/ || exit 1

# Configuration and setup files
echo "  → requirements.txt"
scp $PROJECT_DIR/pi/requirements.txt $PI_USER@$PI_IP:~/smart-attendance/ || exit 1

echo "  → RFID demo script"
scp $PROJECT_DIR/pi/demo_rfid_integration.py $PI_USER@$PI_IP:~/smart-attendance/ || exit 1

echo "  → Setup guide"
scp $PROJECT_DIR/pi/RASPBERRY_PI_SETUP.md $PI_USER@$PI_IP:~/smart-attendance/ || exit 1

# Transfer connection config
echo "  → connection configuration"
scp $PROJECT_DIR/pi_connection_config.json $PI_USER@$PI_IP:~/smart-attendance/ || exit 1

echo "✅ File transfer complete!"

# Setup Pi environment
echo "🔧 Setting up Pi environment..."
ssh $PI_USER@$PI_IP << 'EOF'
cd ~/smart-attendance

echo "📦 Installing Python dependencies..."
sudo apt update -qq
sudo apt install -y python3-pip python3-dev

echo "📡 Installing scanner requirements..."
pip3 install requests --user

echo "🔧 Setting up system requirements..."
sudo apt install -y wireless-tools net-tools bluetooth bluez

echo "✅ Pi setup complete!"

echo "📋 Your scanner is ready!"
echo "Configuration:"
echo "  Backend: http://100.104.166.12:8000"
echo "  Device ID: PI_HIMANSHU_MAIN"
echo "  Classroom: ROOM_A_101"
echo ""
echo "To run the scanner:"
echo "  sudo python3 pi_client_rfid.py"
echo ""
echo "Files in ~/smart-attendance:"
ls -la ~/smart-attendance/
EOF

echo ""
echo "🎉 Raspberry Pi Setup Complete!"
echo "=========================================================="
echo "Your Pi is now configured and ready to connect to the website!"
echo ""
echo "Next steps:"
echo "1. SSH into your Pi: ssh pi@$PI_IP"
echo "2. Navigate to scanner: cd ~/smart-attendance"
echo "3. Start scanning: sudo python3 pi_client_rfid.py"
echo ""
echo "Monitor on website:"
echo "• Open: http://localhost:5173"
echo "• Login: dandekarhimanshu2006@gmail.com / password123"
echo "• Go to: Admin Dashboard → Device Management"
echo ""
echo "🍓 Your Pi will now automatically detect students and send data to your website!"