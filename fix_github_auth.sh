#!/bin/bash

# Fix GitHub Authentication Script
echo "🔐 GitHub Authentication Fix"
echo "=========================="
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
    echo "This script will help you fix GitHub authentication issues."
    echo ""
    echo "GitHub no longer supports password authentication for Git operations."
    echo "You need to use either:"
    echo "  1. Personal Access Token (PAT)"
    echo "  2. SSH Keys"
    echo ""
}

check_current_setup() {
    print_status "Checking current Git configuration..."
    
    # Check current remote
    CURRENT_REMOTE=$(git remote get-url origin 2>/dev/null)
    if [ -z "$CURRENT_REMOTE" ]; then
        print_error "No Git remote configured"
        return 1
    fi
    
    echo "Current remote URL: $CURRENT_REMOTE"
    
    # Check if it's HTTPS or SSH
    if [[ $CURRENT_REMOTE == https* ]]; then
        echo "Current setup: HTTPS"
        if [[ $CURRENT_REMOTE == *"token"* ]] || [[ $CURRENT_REMOTE == *":"* ]]; then
            print_success "Looks like you're already using token authentication"
        else
            print_warning "Using password authentication (not supported)"
        fi
    elif [[ $CURRENT_REMOTE == git@* ]]; then
        echo "Current setup: SSH"
        print_success "SSH authentication is properly configured"
    else
        print_warning "Unknown remote format"
    fi
    
    return 0
}

setup_personal_access_token() {
    echo ""
    echo "🔧 Setting up Personal Access Token authentication"
    echo "================================================"
    echo ""
    
    echo "STEP 1: Create a Personal Access Token"
    echo "1. Go to: https://github.com/settings/tokens"
    echo "2. Click 'Generate new token' (classic)"
    echo "3. Give it a name like 'Smart Attendance Deployment'"
    echo "4. Set expiration (recommend 'No expiration')"
    echo "5. Select scopes:"
    echo "   - ✅ repo (full control of private repositories)"
    echo "   - ✅ workflow (update GitHub Actions workflow files)"
    echo "   - ✅ write:packages (upload packages)"
    echo "6. Click 'Generate token'"
    echo "7. COPY THE TOKEN (you won't see it again!)"
    echo ""
    
    read -p "Press ENTER after you've created your Personal Access Token..."
    
    echo ""
    echo "STEP 2: Enter your GitHub information"
    read -p "GitHub username (e.g., pruthviraj): " USERNAME
    read -s -p "Personal Access Token: " TOKEN
    echo ""
    
    if [ -z "$USERNAME" ] || [ -z "$TOKEN" ]; then
        print_error "Username and token are required"
        return 1
    fi
    
    echo ""
    echo "STEP 3: Updating Git remote URL"
    cd /Users/pruthviraj/smart-attendance
    
    # Update remote URL
    git remote set-url origin https://$USERNAME:$TOKEN@github.com/pruthviraj/smart-attendance-system.git
    
    print_success "Git remote URL updated"
    echo "New remote URL: https://$USERNAME:***@github.com/pruthviraj/smart-attendance-system.git"
    
    echo ""
    echo "STEP 4: Testing authentication"
    echo "Running: git push origin main"
    echo ""
    
    git push origin main
    if [ $? -eq 0 ]; then
        print_success "Authentication successful!"
        return 0
    else
        print_error "Authentication failed"
        echo "Please check your token and try again"
        return 1
    fi
}

setup_ssh_authentication() {
    echo ""
    echo "🔑 Setting up SSH Authentication"
    echo "=============================="
    echo ""
    
    echo "STEP 1: Generate SSH Key (if you don't have one)"
    echo "Running: ssh-keygen -t ed25519 -C 'pruthvirajpedgaonkar039@gmail.com'"
    echo ""
    
    ssh-keygen -t ed25519 -C "pruthvirajpedgaonkar039@gmail.com"
    
    echo ""
    echo "STEP 2: Add SSH Key to SSH Agent"
    echo "Running: eval \"\$(ssh-agent -s)\" && ssh-add ~/.ssh/id_ed25519"
    echo ""
    
    eval "$(ssh-agent -s)"
    ssh-add ~/.ssh/id_ed25519
    
    echo ""
    echo "STEP 3: Add SSH Key to GitHub"
    echo "1. Copy your public key:"
    echo "   cat ~/.ssh/id_ed25519.pub"
    echo "2. Go to: https://github.com/settings/keys"
    echo "3. Click 'New SSH key'"
    echo "4. Paste your key in the 'Key' field"
    echo "5. Give it a title like 'Smart Attendance System'"
    echo "6. Select type 'Authentication'"
    echo "7. Click 'Add SSH key'"
    echo ""
    
    read -p "Press ENTER after you've added your SSH key to GitHub..."
    
    echo ""
    echo "STEP 4: Update Git Remote to Use SSH"
    cd /Users/pruthviraj/smart-attendance
    git remote set-url origin git@github.com:pruthviraj/smart-attendance-system.git
    
    print_success "Git remote URL updated to SSH"
    
    echo ""
    echo "STEP 5: Testing SSH authentication"
    echo "Running: git push origin main"
    echo ""
    
    git push origin main
    if [ $? -eq 0 ]; then
        print_success "SSH authentication successful!"
        return 0
    else
        print_error "SSH authentication failed"
        echo "Please check your SSH key setup and try again"
        return 1
    fi
}

show_menu() {
    echo ""
    echo "Choose authentication method:"
    echo "1. Personal Access Token (easier, recommended)"
    echo "2. SSH Keys (more secure)"
    echo "3. Exit"
    echo ""
    
    read -p "Enter your choice (1-3): " CHOICE
    
    case $CHOICE in
        1)
            setup_personal_access_token
            ;;
        2)
            setup_ssh_authentication
            ;;
        3)
            echo "Exiting..."
            exit 0
            ;;
        *)
            print_error "Invalid choice"
            show_menu
            ;;
    esac
}

main() {
    show_intro
    check_current_setup
    show_menu
}

# Run main function
main