#!/usr/bin/env python3
"""
Check Deployment Readiness Script
Verifies if all files are ready for Render.com deployment
"""

import os
import sys
from pathlib import Path

def check_file_exists(filepath, description):
    """Check if a file exists and print status"""
    if os.path.exists(filepath):
        print(f"✅ {description}")
        return True
    else:
        print(f"❌ {description} - MISSING")
        return False

def check_directory_exists(dirpath, description):
    """Check if a directory exists and print status"""
    if os.path.exists(dirpath) and os.path.isdir(dirpath):
        print(f"✅ {description}")
        return True
    else:
        print(f"❌ {description} - MISSING")
        return False

def check_git_repo():
    """Check if current directory is a git repository"""
    if os.path.exists('.git') and os.path.isdir('.git'):
        print("✅ Git repository")
        return True
    else:
        print("❌ Git repository - MISSING")
        return False

def check_git_remote():
    """Check if git remote is configured"""
    try:
        import subprocess
        result = subprocess.run(['git', 'remote', '-v'], 
                              capture_output=True, text=True)
        if result.returncode == 0 and 'origin' in result.stdout:
            print("✅ Git remote configured")
            return True
        else:
            print("❌ Git remote - NOT CONFIGURED")
            return False
    except Exception:
        print("❌ Git remote - ERROR CHECKING")
        return False

def main():
    print("🔍 Smart Attendance System - Deployment Readiness Check")
    print("=" * 55)
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    all_ready = True
    
    # Check essential files
    print("\n📁 Checking essential files...")
    files_to_check = [
        ("requirements.txt", "Dependencies file"),
        ("render.yaml", "Render configuration"),
        ("backend/app/main.py", "Backend application"),
        ("frontend/index.html", "Frontend application"),
        (".gitignore", "Git ignore file"),
    ]
    
    for filepath, description in files_to_check:
        if not check_file_exists(filepath, description):
            all_ready = False
    
    # Check directories
    print("\n📂 Checking directories...")
    dirs_to_check = [
        ("backend", "Backend directory"),
        ("frontend", "Frontend directory"),
    ]
    
    for dirpath, description in dirs_to_check:
        if not check_directory_exists(dirpath, description):
            all_ready = False
    
    # Check Git repository
    print("\n🔧 Checking Git repository...")
    if not check_git_repo():
        all_ready = False
    
    if not check_git_remote():
        all_ready = False
    
    # Summary
    print("\n" + "=" * 55)
    if all_ready:
        print("🎉 ALL CHECKS PASSED! Ready for deployment to Render.com")
        print("\n🚀 Next steps:")
        print("   1. Run: ./deploy_to_render.sh")
        print("   2. Follow instructions in browser")
        print("   3. Your website will be live in 5-10 minutes!")
    else:
        print("⚠️  SOME CHECKS FAILED! Please fix issues before deployment")
        print("\n📋 Check the missing files above and ensure they exist")
    
    return all_ready

if __name__ == "__main__":
    ready = main()
    sys.exit(0 if ready else 1)