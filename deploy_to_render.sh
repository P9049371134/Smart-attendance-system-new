#!/bin/bash

# Deploy to Render.com - Simple Deployment Script
echo "🚀 Deploying Smart Attendance System to Render.com"
echo "================================================="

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

# Check if git repository is clean
check_git_status() {
    print_status "Checking Git repository status..."
    
    if [[ -n $(git status --porcelain) ]]; then
        print_warning "You have uncommitted changes. Would you like to commit them?"
        read -p "Commit changes? (y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            read -p "Enter commit message: " commit_message
            git add .
            git commit -m "$commit_message"
            print_success "Changes committed"
        else
            print_warning "Proceeding with deployment without committing changes"
        fi
    else
        print_success "Git repository is clean"
    fi
}

# Push to GitHub
push_to_github() {
    print_status "Pushing to GitHub..."
    
    git push origin main
    
    if [ $? -eq 0 ]; then
        print_success "Code pushed to GitHub successfully"
    else
        print_error "Failed to push to GitHub"
        echo "Please check your internet connection and GitHub credentials"
        exit 1
    fi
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
    print_status "Starting deployment process..."
    
    # Check Git status
    check_git_status
    
    # Push to GitHub
    push_to_github
    
    # Open Render dashboard
    open_render_dashboard
    
    # Show instructions
    show_instructions
    
    print_success "🎉 Deployment preparation completed!"
    echo ""
    echo "✅ Your code is now on GitHub"
    echo "✅ Render dashboard is open in your browser"
    echo "📋 Follow the instructions above to complete deployment"
    echo ""
}

# Run main function
main