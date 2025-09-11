#!/bin/bash

# Start Deployment - Interactive Guide
echo "🚀 Smart Attendance System - Deployment Assistant"
echo "================================================"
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

show_welcome() {
    echo "👋 Welcome to the Smart Attendance System Deployment Assistant!"
    echo ""
    echo "This assistant will guide you through deploying your website to Render.com"
    echo "where it will be available 24/7 for FREE."
    echo ""
    echo "📋 What we'll do:"
    echo "  1. Verify your system is ready"
    echo "  2. Push your code to GitHub"
    echo "  3. Open Render.com dashboard"
    echo "  4. Show you exactly what to click"
    echo ""
}

check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check if git is installed
    if ! command -v git &> /dev/null; then
        print_error "Git is not installed. Please install Git first."
        exit 1
    fi
    
    # Check if we're in the right directory
    if [ ! -f "requirements.txt" ] || [ ! -d "backend" ] || [ ! -d "frontend" ]; then
        print_error "This doesn't look like the Smart Attendance System directory."
        print_error "Please run this script from the project root directory."
        exit 1
    fi
    
    print_success "All prerequisites met"
}

show_deployment_plan() {
    echo ""
    echo "📋 DEPLOYMENT PLAN:"
    echo "=================="
    echo "1. Verify deployment readiness"
    echo "2. Commit any pending changes"
    echo "3. Push code to GitHub"
    echo "4. Open Render.com dashboard"
    echo "5. Guide you through Render setup"
    echo ""
}

confirm_start() {
    read -p "Ready to start deployment? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Deployment cancelled. Run this script again when you're ready."
        exit 0
    fi
}

run_readiness_check() {
    print_status "Running deployment readiness check..."
    python3 check_deployment_readiness.py
    if [ $? -ne 0 ]; then
        print_error "Readiness check failed. Please fix issues before continuing."
        exit 1
    fi
    print_success "Readiness check passed"
}

commit_changes() {
    print_status "Checking for uncommitted changes..."
    if [[ -n $(git status --porcelain) ]]; then
        print_warning "You have uncommitted changes."
        read -p "Commit them now? (y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            read -p "Enter commit message: " commit_message
            git add .
            git commit -m "$commit_message"
            print_success "Changes committed"
        else
            print_warning "Proceeding without committing changes"
        fi
    else
        print_success "No uncommitted changes"
    fi
}

push_to_github() {
    print_status "Pushing code to GitHub..."
    git push origin main
    if [ $? -eq 0 ]; then
        print_success "Code pushed to GitHub successfully"
    else
        print_error "Failed to push to GitHub"
        echo "Please check your internet connection and GitHub credentials"
        exit 1
    fi
}

open_render_dashboard() {
    print_status "Opening Render.com dashboard..."
    
    # Check OS and open browser
    if [[ "$OSTYPE" == "darwin"* ]]; then
        open https://dashboard.render.com
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        xdg-open https://dashboard.render.com
    elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        start https://dashboard.render.com
    else
        echo "Please open https://dashboard.render.com in your browser"
    fi
    
    print_success "Render dashboard opened"
}

show_render_instructions() {
    echo ""
    echo "📋 RENDER.COM SETUP INSTRUCTIONS:"
    echo "================================"
    echo "1. ${BLUE}CREATE ACCOUNT${NC} (if you haven't already):"
    echo "   • Sign up with GitHub"
    echo "   • Connect your GitHub account"
    echo ""
    echo "2. ${BLUE}DEPLOY YOUR APPLICATION${NC}:"
    echo "   • Click 'New +'"
    echo "   • Select 'Web Service'"
    echo "   • Connect pruthviraj/smart-attendance-system"
    echo ""
    echo "3. ${BLUE}CONFIGURE SETTINGS${NC}:"
    echo "   • Name: smart-attendance-system"
    echo "   • Branch: main"
    echo "   • Build Command: pip install -r requirements.txt"
    echo "   • Start Command: cd backend && uvicorn app.main:app --host 0.0.0.0 --port \$PORT"
    echo ""
    echo "4. ${BLUE}ADD ENVIRONMENT VARIABLES${NC}:"
    echo "   • Click 'Advanced'"
    echo "   • Add these variables:"
    echo "     ADMIN_EMAIL = pruthvirajpedgaonkar039@gmail.com"
    echo "     ADMIN_PASSWORD = Pruthviraj@123"
    echo "     PYTHONPATH = /opt/render/project/src/backend"
    echo ""
    echo "5. ${BLUE}DEPLOY${NC}:"
    echo "   • Click 'Create Web Service'"
    echo "   • Wait 5-10 minutes"
    echo "   • Your URL will appear when ready"
}

show_next_steps() {
    echo ""
    echo "📋 NEXT STEPS AFTER DEPLOYMENT:"
    echo "=============================="
    echo "1. Note your website URL from Render dashboard"
    echo "2. Test admin login:"
    echo "   • Email: pruthvirajpedgaonkar039@gmail.com"
    echo "   • Password: Pruthviraj@123"
    echo "3. Set up Raspberry Pi using AUTOMATION_GUIDE.md"
    echo "4. Start using your smart attendance system!"
    echo ""
    echo "📚 Helpful Documentation:"
    echo "   • FINAL_DEPLOYMENT_SUMMARY.md - Complete overview"
    echo "   • RENDER_DEPLOYMENT_STEP_BY_STEP.md - Detailed guide"
    echo "   • AUTOMATION_GUIDE.md - Pi setup instructions"
}

main() {
    show_welcome
    check_prerequisites
    show_deployment_plan
    confirm_start
    
    run_readiness_check
    commit_changes
    push_to_github
    open_render_dashboard
    show_render_instructions
    show_next_steps
    
    print_success "🎉 Deployment preparation completed!"
    echo ""
    echo "✅ Your code is now on GitHub"
    echo "✅ Render dashboard is open in your browser"
    echo "📋 Follow the instructions above to complete deployment"
    echo ""
    echo "For detailed instructions, read: FINAL_DEPLOYMENT_SUMMARY.md"
}

# Run main function
main