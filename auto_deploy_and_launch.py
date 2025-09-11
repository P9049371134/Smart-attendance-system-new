#!/usr/bin/env python3
"""
Auto Deploy and Launch
One-click deployment and launch of Smart Attendance System
"""

import os
import sys
import subprocess
import webbrowser
from pathlib import Path

def print_header():
    print("=" * 60)
    print("🚀 SMART ATTENDANCE SYSTEM - AUTO DEPLOY & LAUNCH")
    print("=" * 60)
    print("")

def print_status(message):
    print(f"[INFO] {message}")

def print_success(message):
    print(f"[SUCCESS] {message}")

def print_error(message):
    print(f"[ERROR] {message}")

def check_prerequisites():
    """Check if required tools are installed"""
    print_status("Checking prerequisites...")
    
    # Check Git
    try:
        subprocess.run(["git", "--version"], capture_output=True, check=True)
        print_success("Git is installed")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print_error("Git is not installed. Please install Git first.")
        return False
    
    # Check if we're in the right directory
    required_files = ["requirements.txt", "render.yaml", "backend/app/main.py"]
    for file in required_files:
        if not os.path.exists(file):
            print_error(f"Missing required file: {file}")
            print_error("Please run this script from the project root directory.")
            return False
    
    print_success("All prerequisites met")
    return True

def verify_repository():
    """Verify Git repository status"""
    print_status("Verifying Git repository...")
    
    try:
        # Check if it's a git repository
        result = subprocess.run(["git", "rev-parse", "--git-dir"], 
                              capture_output=True, text=True, check=True)
        
        # Check status
        result = subprocess.run(["git", "status", "--porcelain"], 
                              capture_output=True, text=True, check=True)
        
        if result.stdout.strip():
            print_status("You have uncommitted changes. Committing them now...")
            subprocess.run(["git", "add", "."], check=True)
            subprocess.run(["git", "commit", "-m", "Auto-commit for deployment"], check=True)
            print_success("Changes committed")
        else:
            print_success("Repository is clean")
            
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Git repository error: {e}")
        return False

def push_to_github():
    """Push code to GitHub"""
    print_status("Pushing code to GitHub...")
    
    try:
        subprocess.run(["git", "push", "origin", "main"], check=True)
        print_success("Code pushed to GitHub successfully")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Failed to push to GitHub: {e}")
        return False

def open_render_dashboard():
    """Open Render.com dashboard in browser"""
    print_status("Opening Render.com dashboard...")
    
    try:
        webbrowser.open("https://dashboard.render.com")
        print_success("Render dashboard opened in your browser")
        return True
    except Exception as e:
        print_error(f"Failed to open browser: {e}")
        print_status("Please manually open https://dashboard.render.com")
        return False

def show_deployment_instructions():
    """Show deployment instructions"""
    print("")
    print("=" * 60)
    print("📋 DEPLOYMENT INSTRUCTIONS")
    print("=" * 60)
    print("")
    print("FOLLOW THESE STEPS IN YOUR BROWSER:")
    print("")
    print("1. CREATE RENDER ACCOUNT (if you haven't already):")
    print("   • Sign up with GitHub")
    print("   • Connect your GitHub account")
    print("")
    print("2. DEPLOY YOUR APPLICATION:")
    print("   • Click 'New +'")
    print("   • Select 'Web Service'")
    print("   • Connect pruthviraj/smart-attendance-system")
    print("")
    print("3. CONFIGURE SETTINGS:")
    print("   • Name: smart-attendance-system")
    print("   • Branch: main")
    print("   • Build Command: pip install -r requirements.txt")
    print("   • Start Command: cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT")
    print("")
    print("4. ADD ENVIRONMENT VARIABLES:")
    print("   • Click 'Advanced'")
    print("   • Add these variables:")
    print("     ADMIN_EMAIL = pruthvirajpedgaonkar039@gmail.com")
    print("     ADMIN_PASSWORD = Pruthviraj@123")
    print("     PYTHONPATH = /opt/render/project/src/backend")
    print("")
    print("5. DEPLOY:")
    print("   • Click 'Create Web Service'")
    print("   • Wait 5-10 minutes")
    print("   • Your URL will appear when ready")
    print("")

def show_next_steps():
    """Show next steps"""
    print("=" * 60)
    print("📋 NEXT STEPS AFTER DEPLOYMENT")
    print("=" * 60)
    print("")
    print("1. Note your website URL from Render dashboard")
    print("2. Test admin login:")
    print("   • Email: pruthvirajpedgaonkar039@gmail.com")
    print("   • Password: Pruthviraj@123")
    print("3. Setup Raspberry Pi:")
    print("   • Run: ./transfer_to_pi.sh")
    print("   • Follow instructions in AUTOMATION_GUIDE.md")
    print("")

def show_success_message():
    """Show success message"""
    print("=" * 60)
    print("🎉 DEPLOYMENT PREPARATION COMPLETED!")
    print("=" * 60)
    print("")
    print("✅ Your code is now on GitHub")
    print("✅ Render dashboard is open in your browser")
    print("✅ Follow the instructions above to complete deployment")
    print("")
    print("Your website will be live in 5-10 minutes! 🚀")
    print("")

def main():
    print_header()
    
    # Check prerequisites
    if not check_prerequisites():
        sys.exit(1)
    
    # Verify repository
    if not verify_repository():
        sys.exit(1)
    
    # Push to GitHub
    if not push_to_github():
        sys.exit(1)
    
    # Open Render dashboard
    open_render_dashboard()
    
    # Show instructions
    show_deployment_instructions()
    show_next_steps()
    show_success_message()
    
    print("For detailed instructions, read: GITHUB_TO_RENDER_DEPLOYMENT.md")
    print("For automation guide, read: AUTOMATION_GUIDE.md")

if __name__ == "__main__":
    main()