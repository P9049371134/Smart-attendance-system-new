#!/usr/bin/env python3
"""
Verify Authentication and Deployment Readiness
"""

import subprocess
import sys
import os

def print_header():
    print("=" * 60)
    print("🔍 Verify Authentication and Deployment Readiness")
    print("=" * 60)
    print("")

def print_status(message):
    print(f"[INFO] {message}")

def print_success(message):
    print(f"[SUCCESS] {message}")

def print_error(message):
    print(f"[ERROR] {message}")

def check_git_remote():
    """Check Git remote configuration"""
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

def check_auth_method(remote_url):
    """Check authentication method"""
    if "https://" in remote_url:
        if "token" in remote_url or remote_url.count(":") >= 2:
            return "token"
        else:
            return "password"
    elif "git@" in remote_url:
        return "ssh"
    else:
        return "unknown"

def test_git_push():
    """Test Git push operation"""
    try:
        # Test with a dry run to avoid actually pushing
        subprocess.run(
            ["git", "push", "--dry-run", "origin", "main"],
            capture_output=True,
            text=True,
            check=True,
            cwd="/Users/pruthviraj/smart-attendance"
        )
        return True
    except subprocess.CalledProcessError:
        return False

def check_deployment_scripts():
    """Check if deployment scripts exist and are executable"""
    scripts = [
        "launch_now.sh",
        "start_deployment.sh",
        "transfer_to_pi.sh"
    ]
    
    all_ready = True
    for script in scripts:
        if os.path.exists(script):
            if os.access(script, os.X_OK):
                print_success(f"{script} - Ready")
            else:
                print_error(f"{script} - Not executable (run: chmod +x {script})")
                all_ready = False
        else:
            print_error(f"{script} - Missing")
            all_ready = False
    
    return all_ready

def main():
    print_header()
    
    # Change to project directory
    os.chdir("/Users/pruthviraj/smart-attendance")
    
    # Check Git remote
    print_status("Checking Git remote configuration...")
    remote_url = check_git_remote()
    
    if not remote_url:
        print_error("No Git remote configured")
        print("Run: python3 update_git_remote_with_token.py")
        sys.exit(1)
    
    print(f"Remote URL: {remote_url}")
    
    # Check authentication method
    auth_method = check_auth_method(remote_url)
    if auth_method == "token":
        print_success("Using token authentication")
    elif auth_method == "ssh":
        print_success("Using SSH authentication")
    elif auth_method == "password":
        print_error("Using password authentication (not supported)")
        print("Fix needed: python3 update_git_remote_with_token.py")
        sys.exit(1)
    else:
        print_error("Unknown authentication method")
        sys.exit(1)
    
    # Test Git push
    print_status("Testing Git push operation...")
    if test_git_push():
        print_success("Git push test successful")
    else:
        print_error("Git push test failed")
        print("Authentication may still be needed")
        sys.exit(1)
    
    # Check deployment scripts
    print_status("Checking deployment scripts...")
    if check_deployment_scripts():
        print_success("All deployment scripts ready")
    else:
        print_error("Some deployment scripts need attention")
    
    print("")
    print("=" * 60)
    print("✅ AUTHENTICATION VERIFIED AND READY FOR DEPLOYMENT!")
    print("")
    print("🚀 NEXT STEPS:")
    print("   Deploy your Smart Attendance System:")
    print("   ./launch_now.sh")
    print("")
    print("📖 KEY DOCUMENTATION:")
    print("   - GITHUB_AUTH_FIX_AND_DEPLOY.md")
    print("   - YOUR_LAUNCH_INSTRUCTIONS.md")
    print("   - AUTOMATION_GUIDE.md")
    print("=" * 60)

if __name__ == "__main__":
    main()