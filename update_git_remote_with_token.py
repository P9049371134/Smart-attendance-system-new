#!/usr/bin/env python3
"""
Update Git Remote with Personal Access Token
Simple script to help update your Git remote URL with a token
"""

import subprocess
import sys
import os

def print_header():
    print("=" * 60)
    print("🔐 Update Git Remote with Personal Access Token")
    print("=" * 60)
    print("")

def print_status(message):
    print(f"[INFO] {message}")

def print_success(message):
    print(f"[SUCCESS] {message}")

def print_error(message):
    print(f"[ERROR] {message}")

def get_current_remote():
    """Get current Git remote URL"""
    try:
        result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            check=True,
            cwd="/Users/pruthviraj/smart-attendance"
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return None

def update_git_remote(username, token):
    """Update Git remote URL with token"""
    new_url = f"https://{username}:{token}@github.com/pruthviraj/smart-attendance-system.git"
    
    try:
        subprocess.run(
            ["git", "remote", "set-url", "origin", new_url],
            capture_output=True,
            text=True,
            check=True,
            cwd="/Users/pruthviraj/smart-attendance"
        )
        return True, new_url
    except subprocess.CalledProcessError as e:
        return False, str(e)

def main():
    print_header()
    
    # Change to project directory
    os.chdir("/Users/pruthviraj/smart-attendance")
    
    # Show current remote
    current_remote = get_current_remote()
    if current_remote:
        print(f"Current remote URL: {current_remote}")
    else:
        print_error("No Git remote configured")
        sys.exit(1)
    
    # Check if already using token
    if "token" in current_remote.lower() or current_remote.count(":") >= 2:
        print_success("Already using token authentication!")
        print("You can now proceed with deployment.")
        sys.exit(0)
    
    print("")
    print("🔧 To fix GitHub authentication, you need a Personal Access Token.")
    print("")
    print("STEP 1: Create a Personal Access Token")
    print("1. Go to: https://github.com/settings/tokens")
    print("2. Click 'Generate new token' (classic)")
    print("3. Give it a name like 'Smart Attendance Deployment'")
    print("4. Set expiration to 'No expiration'")
    print("5. Select scopes: repo, workflow, write:packages")
    print("6. Click 'Generate token'")
    print("7. COPY THE TOKEN (you won't see it again!)")
    print("")
    
    # Get user input
    username = input("Enter your GitHub username (e.g., pruthviraj): ").strip()
    if not username:
        print_error("Username is required")
        sys.exit(1)
    
    token = input("Enter your Personal Access Token: ").strip()
    if not token:
        print_error("Token is required")
        sys.exit(1)
    
    # Update remote URL
    print("")
    print_status("Updating Git remote URL...")
    
    success, result = update_git_remote(username, token)
    if success:
        print_success("Git remote URL updated successfully!")
        print(f"New remote URL: https://{username}:***@github.com/pruthviraj/smart-attendance-system.git")
        
        print("")
        print("✅ GitHub authentication is now fixed!")
        print("")
        print("🚀 NEXT STEPS:")
        print("   Deploy your Smart Attendance System:")
        print("   ./launch_now.sh")
    else:
        print_error(f"Failed to update Git remote: {result}")
        print("")
        print("🔧 Try running this command manually:")
        print(f"   git remote set-url origin https://{username}:YOUR_TOKEN@github.com/pruthviraj/smart-attendance-system.git")

if __name__ == "__main__":
    main()