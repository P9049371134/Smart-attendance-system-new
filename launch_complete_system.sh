#!/bin/bash

# Launch Complete System
# One command to launch your entire Smart Attendance System

echo "🚀 LAUNCHING SMART ATTENDANCE SYSTEM"
echo "===================================="
echo ""
echo "🎉 Congratulations! You're about to launch your complete"
echo "   Smart Attendance System with FREE 24/7 hosting!"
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

show_intro() {
    echo "📋 WHAT THIS WILL DO:"
    echo "   1. Verify your system is ready"
    echo "   2. Push your code to GitHub"
    echo "   3. Deploy your website to Render.com (FREE)"
    echo "   4. Open documentation and dashboard"
    echo ""
    echo "⏰ TIMELINE:"
    echo "   - Website deployment: 5-10 minutes"
    echo "   - Pi setup: 5 minutes (after website is live)"
    echo ""
}

confirm_launch() {
    read -p "Ready to launch your FREE 24/7 website? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Launch cancelled. Run this script again when you're ready."
        exit 0
    fi
}

run_final_check() {
    print_status "Running final system check..."
    python3 system_status_check.py
    if [ $? -ne 0 ]; then
        print_error "System check failed. Please fix issues before launching."
        exit 1
    fi
    print_success "All systems ready for launch!"
}

open_documentation() {
    print_status "Opening launch instructions..."
    
    # Check OS and open documentation
    if [[ "$OSTYPE" == "darwin"* ]]; then
        open YOUR_LAUNCH_INSTRUCTIONS.md
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        xdg-open YOUR_LAUNCH_INSTRUCTIONS.md
    elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        start YOUR_LAUNCH_INSTRUCTIONS.md
    else
        echo "Please open YOUR_LAUNCH_INSTRUCTIONS.md in your text editor"
    fi
}

start_deployment() {
    print_status "Starting deployment process..."
    echo ""
    echo "🔄 The deployment assistant will now:"
    echo "   1. Push your code to GitHub"
    echo "   2. Open Render.com dashboard"
    echo "   3. Guide you through final setup"
    echo ""
    echo "🎯 FOLLOW THESE STEPS:"
    echo "   1. Press ENTER to continue in the deployment assistant"
    echo "   2. Follow the browser instructions"
    echo "   3. Wait 5-10 minutes for deployment"
    echo "   4. Test your website when it's live"
    echo ""
    
    read -p "Press ENTER to launch deployment assistant..."
    
    # Run the deployment assistant
    ./start_deployment.sh
}

show_next_steps() {
    echo ""
    echo "📋 NEXT STEPS AFTER WEBSITE IS LIVE:"
    echo "==================================="
    echo "1. Note your website URL from Render dashboard"
    echo "2. Test admin login:"
    echo "   • Email: pruthvirajpedgaonkar039@gmail.com"
    echo "   • Password: Pruthviraj@123"
    echo "3. Setup your Raspberry Pi:"
    echo "   • Run: ./transfer_to_pi.sh"
    echo "   • Follow the instructions"
    echo "4. Your Pi will auto-connect to your website!"
    echo ""
}

show_success_message() {
    echo ""
    echo "🎉 SUCCESS! WHAT YOU'VE ACHIEVED:"
    echo "================================"
    echo "✅ FREE 24/7 website hosting"
    echo "✅ Website accessible from anywhere"
    echo "✅ Automatic SSL certificate"
    echo "✅ Auto-deployment with code updates"
    echo "✅ Zero-intervention Raspberry Pi"
    echo "✅ Complete attendance tracking system"
    echo ""
    echo "Your Smart Attendance System is now LIVE! 🚀"
    echo ""
}

main() {
    show_intro
    confirm_launch
    run_final_check
    open_documentation
    start_deployment
    show_next_steps
    show_success_message
}

# Run main function
main