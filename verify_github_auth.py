#!/usr/bin/env python3
"""
Verify GitHub Authentication
Checks if GitHub authentication is properly configured
"""

import subprocess
import sys
import os

def print_header():
    print("=" * 50)
    print("🔍 GitHub Authentication Verification")
    print("=" * 50)
    print("")

def print_status(message):
    print(f"[INFO] {message}")

def print_success(message):
    print(f"[SUCCESS] {message}")

def print_error(message):
    print(f"[ERROR] {message}")

def check_git_remote():
    """Check if Git remote is configured"""
    print_status("Checking Git remote configuration...")
    
    try:
        result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            check=True,
            cwd="/Users/pruthviraj/smart-attendance"
        )
        
        remote_url = result.stdout.strip()
        print(f"Remote URL: {remote_url}")
        
        if "github.com" in remote_url:
            print_success("GitHub remote is configured")
            return True, remote_url
        else:
            print_error("Remote is not configured for GitHub")
            return False, None
            
    except subprocess.CalledProcessError:
        print_error("No Git remote configured")
        return False, None

def check_authentication_method(remote_url):
    """Check what authentication method is being used"""
    print_status("Checking authentication method...")
    
    if remote_url.startswith("https://"):
        if "token" in remote_url or remote_url.count(":") >= 2:
            print_success("Using token authentication (HTTPS)")
            return "https-token"
        else:
            print_error("Using password authentication (not supported)")
            return "https-password"
    elif remote_url.startswith("git@"):
        print_success("Using SSH authentication")
        return "ssh"
    else:
        print_error("Unknown authentication method")
        return "unknown"

def test_git_operation():
    """Test a simple Git operation"""
    print_status("Testing Git operation...")
    
    try:
        # Test git fetch (read operation)
        subprocess.run(
            ["git", "fetch", "--dry-run"],
            capture_output=True,
            text=True,
            check=True,
            cwd="/Users/pruthviraj/smart-attendance"
        )
        
        print_success("Git operation successful")
        return True
        
    except subprocess.CalledProcessError as e:
        print_error(f"Git operation failed: {e.stderr}")
        return False

def main():
    print_header()
    
    # Change to project directory
    os.chdir("/Users/pruthviraj/smart-attendance")
    
    # Check Git remote
    has_remote, remote_url = check_git_remote()
    if not has_remote:
        print("")
        print("🔧 FIX NEEDED:")
        print("   Run: ./fix_github_auth.sh")
        print("   to configure GitHub authentication")
        sys.exit(1)
    
    # Check authentication method
    auth_method = check_authentication_method(remote_url)
    
    # Test Git operation
    operation_success = test_git_operation()
    
    print("")
    print("=" * 50)
    
    if operation_success:
        print_success("GitHub authentication is properly configured!")
        print("")
        print("🚀 NEXT STEPS:")
        print("   Deploy your Smart Attendance System:")
        print("   ./launch_now.sh")
    else:
        print_error("GitHub authentication needs to be fixed!")
        print("")
        print("🔧 FIX AUTHENTICATION:")
        print("   ./fix_github_auth.sh")
        print("")
        print("📖 READ MORE:")
        print("   GITHUB_AUTHENTICATION_FIX.md")
        sys.exit(1)

if __name__ == "__main__":
    main()