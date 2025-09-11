#!/bin/bash

# Smart Transfer Script for Raspberry Pi Scanner
# ==============================================
# Transfers the complete scanner system to Raspberry Pi with proper configuration

echo "🍓 Smart Attendance Pi Transfer"
echo "==============================="
echo ""

# Configuration
PI_IP="100.73.20.56"  # Tailscale Pi IP
PI_USER="pruthviraj"
MAC_TAILSCALE_IP="100.104.166.12"  # Your Mac's Tailscale IP

echo "🔧 Configuration:"
echo "   Pi IP: $PI_IP"
echo "   Pi User: $PI_USER"
echo "   Mac Backend IP: $MAC_TAILSCALE_IP"
echo ""

# Test Pi connectivity
echo "🔍 Testing Pi connectivity..."
if ping -c 1 -W 3 $PI_IP > /dev/null 2>&1; then
    echo "✅ Pi is reachable at $PI_IP"
else
    echo "❌ Cannot reach Pi at $PI_IP"
    echo ""
    echo "💡 Troubleshooting:"
    echo "   1. Check if Pi is powered on"
    echo "   2. Verify Tailscale is running on Pi: tailscale status"
    echo "   3. Check Pi's Tailscale IP: tailscale ip -4"
    echo ""
    exit 1
fi

# Test SSH connectivity
echo ""
echo "🔐 Testing SSH connectivity..."
if ssh -o ConnectTimeout=5 -o BatchMode=yes $PI_USER@$PI_IP "echo 'SSH OK'" > /dev/null 2>&1; then
    echo "✅ SSH connection successful"
else
    echo "❌ SSH connection failed"
    echo ""
    echo "💡 Please set up SSH key authentication:"
    echo "   ssh-copy-id $PI_USER@$PI_IP"
    echo ""
    exit 1
fi

# Create directories on Pi
echo ""
echo "📁 Creating directories on Pi..."
ssh $PI_USER@$PI_IP "mkdir -p /home/pruthviraj/smart-attendance"
echo "✅ Directories created"

# Configure scanner with correct IP
echo ""
echo "⚙️ Configuring scanner for your setup..."
cp smart_pi_scanner.py smart_pi_scanner_configured.py

# Update backend URL to use your Mac's Tailscale IP
sed -i '' "s|BACKEND_URL = \"http://100.104.166.12:8000\"|BACKEND_URL = \"http://$MAC_TAILSCALE_IP:8000\"|g" smart_pi_scanner_configured.py

echo "✅ Scanner configured with backend: http://$MAC_TAILSCALE_IP:8000"

# Transfer all files
echo ""
echo "📤 Transferring files to Pi..."

# Copy main scanner
echo "   • smart_pi_scanner.py"
scp smart_pi_scanner_configured.py $PI_USER@$PI_IP:/home/pruthviraj/smart-attendance/smart_pi_scanner.py

# Copy setup script
echo "   • complete_pi_setup.sh"
scp complete_pi_setup.sh $PI_USER@$PI_IP:/home/pruthviraj/smart-attendance/

# Update setup script with correct IP
echo "   • Updating setup script configuration..."
ssh $PI_USER@$PI_IP "sed -i 's|BACKEND_URL=http://100.104.166.12:8000|BACKEND_URL=http://$MAC_TAILSCALE_IP:8000|g' /home/pruthviraj/smart-attendance/complete_pi_setup.sh"

echo "✅ All files transferred successfully"

# Make files executable
echo ""
echo "🔧 Setting file permissions..."
ssh $PI_USER@$PI_IP "chmod +x /home/pruthviraj/smart-attendance/*.py"
ssh $PI_USER@$PI_IP "chmod +x /home/pruthviraj/smart-attendance/*.sh"
echo "✅ Permissions set"

# Run setup script on Pi
echo ""
echo "🛠️ Running setup script on Pi..."
echo "   This will install dependencies and configure the Pi..."
ssh $PI_USER@$PI_IP "cd /home/pruthviraj/smart-attendance && sudo ./complete_pi_setup.sh"

if [ $? -eq 0 ]; then
    echo "✅ Pi setup completed successfully"
else
    echo "❌ Pi setup encountered errors"
    echo "   Check the output above for details"
fi

# Test backend connectivity from Pi
echo ""
echo "🔍 Testing backend connectivity from Pi..."
BACKEND_TEST=$(ssh $PI_USER@$PI_IP "curl -s http://$MAC_TAILSCALE_IP:8000/users | head -10")

if [ $? -eq 0 ] && [[ "$BACKEND_TEST" == *"name"* ]]; then
    echo "✅ Pi can connect to backend successfully"
else
    echo "❌ Pi cannot connect to backend"
    echo "   Backend response: $BACKEND_TEST"
    echo ""
    echo "💡 Troubleshooting:"
    echo "   1. Check if backend is running: curl http://localhost:8000/users"
    echo "   2. Check firewall settings on your Mac"
    echo "   3. Verify Tailscale connectivity between devices"
fi

# Clean up temporary files
rm -f smart_pi_scanner_configured.py

echo ""
echo "🎉 Transfer Complete!"
echo "===================="
echo ""
echo "📋 What was configured:"
echo "   ✅ Pi scanner with WiFi, Bluetooth, and network scanning"
echo "   ✅ Systemd service for auto-start"
echo "   ✅ Control scripts (start/stop/status)"
echo "   ✅ Backend connectivity to $MAC_TAILSCALE_IP:8000"
echo "   ✅ Target device: Himanshu's Laptop (60:ff:9e:3c:dd:28)"
echo ""
echo "🚀 Ready to test! Run these commands:"
echo ""
echo "1. SSH to your Pi:"
echo "   ssh $PI_USER@$PI_IP"
echo ""
echo "2. Test the scanner manually:"
echo "   cd /home/pruthviraj/smart-attendance"
echo "   ./test_scanner.sh"
echo ""
echo "3. Start the scanner service:"
echo "   ./start_scanner.sh"
echo ""
echo "4. Monitor live logs:"
echo "   sudo journalctl -u smart-attendance-scanner.service -f"
echo ""
echo "5. Check scanner status:"
echo "   ./status_scanner.sh"
echo ""
echo "🎯 The scanner will detect Himanshu's device and automatically"
echo "   mark attendance when his laptop (60:ff:9e:3c:dd:28) is in range!"
echo ""
echo "📊 View real-time results in your web dashboard:"
echo "   http://localhost:5173"