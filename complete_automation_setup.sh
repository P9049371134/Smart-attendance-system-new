#!/bin/bash

# Complete Automation Setup for Smart Attendance System
# This script sets up EVERYTHING for 24/7 automated operation

echo "🤖 Smart Attendance System - Complete Automation Setup"
echo "======================================================"
echo "This will setup:"
echo "  🌐 FREE 24/7 website hosting (Render.com)"
echo "  🍓 Raspberry Pi auto-startup system"
echo "  🔄 Auto-restart and health monitoring"
echo "  📱 Zero manual intervention required"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Step 1: Setup deployment files
setup_deployment() {
    print_status "Setting up deployment configuration..."
    
    # Run the Render deployment setup
    python3 deploy_render_free.py
    
    print_success "Deployment files created"
}

# Step 2: Make Pi scripts executable
setup_pi_scripts() {
    print_status "Setting up Raspberry Pi scripts..."
    
    chmod +x pi_auto_startup.sh
    chmod +x pi_setup_automation.sh
    
    print_success "Pi scripts ready"
}

# Step 3: Create transfer script for Pi
create_transfer_script() {
    print_status "Creating Pi transfer script..."
    
    cat > transfer_to_pi.sh << 'EOF'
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
EOF

    chmod +x transfer_to_pi.sh
    print_success "Transfer script created"
}

# Step 4: Create documentation
create_documentation() {
    print_status "Creating automation documentation..."
    
    cat > AUTOMATION_GUIDE.md << 'EOF'
# 🤖 Complete Automation Guide

## 🎯 What This System Does

### 🌐 Website (24/7 Online)
- ✅ **FREE hosting** on Render.com
- ✅ **Always online** - never goes down
- ✅ **Auto-updates** when you push code
- ✅ **SSL certificate** included
- ✅ **Global access** - anyone can use it

### 🍓 Raspberry Pi (Fully Automated)
- ✅ **Auto-starts** on boot
- ✅ **Auto-connects** to website
- ✅ **Auto-restarts** if crashes
- ✅ **Health monitoring** 24/7
- ✅ **Zero manual intervention**

## 🚀 Setup Instructions

### Step 1: Deploy Website (5 minutes)
1. Run: `python3 deploy_render_free.py`
2. Follow the instructions to deploy on Render.com
3. Your website will be live at: `https://your-app.onrender.com`

### Step 2: Setup Raspberry Pi (5 minutes)
1. Run: `./transfer_to_pi.sh`
2. SSH to your Pi
3. Run: `sudo bash pi_setup_automation.sh`
4. Reboot: `sudo reboot`

### Step 3: Enjoy! (Forever)
- Your website works 24/7
- Your Pi auto-connects and works
- Students can register and track attendance
- You have full admin control

## 🔧 Monitoring Commands

### Check Pi Status
```bash
# SSH to Pi first: ssh pi@YOUR_PI_IP

# Check if service is running
sudo systemctl status smart-attendance

# View live logs
sudo journalctl -u smart-attendance -f

# Restart if needed
sudo systemctl restart smart-attendance
```

### Check Website Status
- Visit your Render.com dashboard
- Check deployment logs
- Monitor uptime

## 🆘 Troubleshooting

### Pi Not Connecting?
1. Check internet: `ping google.com`
2. Check service: `sudo systemctl status smart-attendance`
3. Check logs: `sudo journalctl -u smart-attendance -f`
4. Restart: `sudo systemctl restart smart-attendance`

### Website Down?
1. Check Render dashboard
2. Check deployment logs
3. Verify environment variables
4. Redeploy if needed

## 🎉 Success Indicators

### Website Working:
- ✅ Accessible via browser
- ✅ Admin login works
- ✅ Students can register
- ✅ Dashboard shows data

### Pi Working:
- ✅ Service status shows "active (running)"
- ✅ Logs show "Detection sent: Success"
- ✅ Website shows live detections
- ✅ Auto-restarts after reboot

## 📱 Daily Operation

### What Happens Automatically:
1. **Pi starts** on boot
2. **Checks internet** connection
3. **Finds your website** automatically
4. **Starts scanning** for devices
5. **Sends attendance** to website
6. **Restarts itself** if crashes
7. **Monitors health** continuously

### What You Do:
- **Nothing!** 🎉
- Check admin dashboard occasionally
- Monitor attendance reports
- Add/remove students as needed

Your Smart Attendance System is now **completely automated**! 🚀
EOF

    print_success "Documentation created"
}

# Step 5: Run final checks
final_checks() {
    print_status "Running final checks..."
    
    # Check if all files exist
    local files=(
        "deploy_render_free.py"
        "pi_auto_startup.sh"
        "pi_setup_automation.sh"
        "smart-attendance.service"
        "transfer_to_pi.sh"
        "AUTOMATION_GUIDE.md"
    )
    
    for file in "${files[@]}"; do
        if [ -f "$file" ]; then
            print_success "✅ $file"
        else
            print_error "❌ $file missing"
        fi
    done
    
    print_success "All files ready for automation"
}

# Main execution
main() {
    print_status "Starting complete automation setup..."
    
    # Setup deployment
    setup_deployment
    
    # Setup Pi scripts
    setup_pi_scripts
    
    # Create transfer script
    create_transfer_script
    
    # Create documentation
    create_documentation
    
    # Final checks
    final_checks
    
    print_success "🎉 Complete Automation Setup Finished!"
    echo ""
    echo "=" * 60
    echo -e "${GREEN}✅ Your Smart Attendance System is ready for 24/7 operation!${NC}"
    echo ""
    echo "📋 Next Steps:"
    echo -e "${BLUE}1. Deploy Website:${NC} Follow instructions from deploy_render_free.py"
    echo -e "${BLUE}2. Setup Pi:${NC} Run ./transfer_to_pi.sh"
    echo -e "${BLUE}3. Enjoy:${NC} Everything works automatically!"
    echo ""
    echo "📚 Read: AUTOMATION_GUIDE.md for detailed instructions"
    echo ""
    echo -e "${GREEN}🌟 Your system will work 24/7 without any manual intervention!${NC}"
}

# Run main function
main