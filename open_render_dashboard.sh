#!/bin/bash

# Open Render.com Dashboard - Simple Script
echo "🚀 Opening Render.com Dashboard"
echo "=============================="

# Colors for output
BLUE='\033[0;34m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

# Open Render.com in browser
open_render_dashboard() {
    print_status "Opening Render.com dashboard..."
    
    # Check if we're on macOS
    if [[ "$OSTYPE" == "darwin"* ]]; then
        open https://dashboard.render.com
    # Check if we're on Linux
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        xdg-open https://dashboard.render.com
    # Check if we're on Windows
    elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        start https://dashboard.render.com
    else
        echo "Please open https://dashboard.render.com in your browser"
    fi
    
    print_success "Render dashboard opened in your browser"
}

# Show deployment instructions
show_instructions() {
    echo ""
    echo "📋 NEXT STEPS - Complete Deployment on Render.com:"
    echo "=================================================="
    echo ""
    echo "1. ${BLUE}CREATE RENDER ACCOUNT${NC} (if you haven't already):"
    echo "   • Go to: https://render.com"
    echo "   • Sign up with GitHub"
    echo "   • Connect your GitHub account"
    echo ""
    echo "2. ${BLUE}DEPLOY YOUR APPLICATION${NC}:"
    echo "   • Click 'New +' in Render dashboard"
    echo "   • Select 'Web Service'"
    echo "   • Connect your GitHub repository: pruthviraj/smart-attendance-system"
    echo "   • Use these settings:"
    echo "     - Name: smart-attendance-system"
    echo "     - Branch: main"
    echo "     - Build Command: pip install -r requirements.txt"
    echo "     - Start Command: cd backend && uvicorn app.main:app --host 0.0.0.0 --port \$PORT"
    echo "     - Instance Type: Free"
    echo ""
    echo "3. ${BLUE}SET ENVIRONMENT VARIABLES${NC}:"
    echo "   • In Render dashboard, go to Environment section"
    echo "   • Add these variables:"
    echo "     ADMIN_EMAIL = pruthvirajpedgaonkar039@gmail.com"
    echo "     ADMIN_PASSWORD = Pruthviraj@123"
    echo "     PYTHONPATH = /opt/render/project/src/backend"
    echo ""
    echo "4. ${BLUE}DEPLOY${NC}:"
    echo "   • Click 'Create Web Service'"
    echo "   • Wait 5-10 minutes for deployment"
    echo "   • Your URL will be: https://smart-attendance-system-XXXX.onrender.com"
    echo ""
    echo "📖 For detailed instructions, read: RENDER_DEPLOYMENT_STEP_BY_STEP.md"
    echo ""
}

# Main execution
main() {
    print_status "Starting Render dashboard process..."
    
    # Open Render dashboard
    open_render_dashboard
    
    # Show instructions
    show_instructions
    
    print_success "🎉 Render dashboard is now open!"
    echo ""
    echo "📋 Follow the instructions above to complete deployment"
    echo ""
}

# Run main function
main