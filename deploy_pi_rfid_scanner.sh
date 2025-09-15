#!/bin/bash

# Deployment script for Pi RFID scanner service
# This script transfers files to the Pi and sets up the systemd service

echo "🍓 Deploying Smart Attendance Pi RFID Scanner to Raspberry Pi..."
echo "========================================================="

# Use your specific Pi details
PI_IP="100.73.20.56"
PI_USER="pruthviraj"

echo "📍 Target Pi: $PI_USER@$PI_IP"

# Check if required files exist
REQUIRED_FILES=("pi/pi_client_rfid.py" "pi_rfid_scanner.service")
for file in "${REQUIRED_FILES[@]}"; do
    if [ ! -f "$file" ]; then
        echo "❌ Required file not found: $file"
        exit 1
    fi
done

echo "✅ All required files found"

# Transfer files to Pi
echo "📡 Transferring files to Pi..."
scp pi/pi_client_rfid.py $PI_USER@$PI_IP:/home/pruthviraj/
scp pi_rfid_scanner.service $PI_USER@$PI_IP:/home/pruthviraj/

if [ $? -ne 0 ]; then
    echo "❌ Failed to transfer files to Pi"
    exit 1
fi

echo "✅ Files transferred successfully"

# Set up the service on Pi
echo "⚙️  Setting up systemd service on Pi..."
ssh $PI_USER@$PI_IP << 'EOF'
    # Make the scanner script executable
    chmod +x /home/pruthviraj/pi_client_rfid.py
    
    # Install required packages
    echo "📦 Installing required packages..."
    sudo apt update
    sudo apt install -y python3 python3-pip wireless-tools bluez nmap
    
    # Install RFID library if not already installed
    pip3 install mfrc522
    
    # Move service file to systemd directory
    sudo mv /home/pruthviraj/pi_rfid_scanner.service /etc/systemd/system/
    
    # Reload systemd daemon
    sudo systemctl daemon-reload
    
    # Enable the service
    sudo systemctl enable pi_rfid_scanner.service
    
    # Start the service
    sudo systemctl start pi_rfid_scanner.service
    
    # Check service status
    echo "🔍 Service status:"
    sudo systemctl status pi_rfid_scanner.service --no-pager -l
    
    echo "✅ Pi RFID scanner service setup complete!"
    echo "📋 To check service status later, run: sudo systemctl status pi_rfid_scanner.service"
    echo "📋 To view logs, run: sudo journalctl -u pi_rfid_scanner.service -f"
EOF

if [ $? -ne 0 ]; then
    echo "❌ Failed to set up service on Pi"
    exit 1
fi

echo "🎉 RFID Deployment completed successfully!"
echo ""
echo "The Pi RFID scanner is now running as a systemd service and will:"
echo "  - Start automatically when the Pi boots"
echo "  - Restart automatically if it crashes"
echo "  - Run continuously in the background"
echo ""
echo "To check the service status, run on your Pi:"
echo "  sudo systemctl status pi_rfid_scanner.service"
echo ""
echo "To view real-time logs, run on your Pi:"
echo "  sudo journalctl -u pi_rfid_scanner.service -f"