#!/usr/bin/env python3
"""
System Status Check
Final verification that everything is ready for deployment
"""

import os
import sys
from pathlib import Path

def check_file_exists(filepath):
    """Check if a file exists"""
    return os.path.exists(filepath)

def check_executable(filepath):
    """Check if a file is executable"""
    return os.access(filepath, os.X_OK)

def main():
    print("🔍 Smart Attendance System - Final Status Check")
    print("=" * 50)
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    # Essential files to check
    essential_files = [
        'requirements.txt',
        'render.yaml',
        'backend/app/main.py',
        'frontend/index.html',
        '.gitignore'
    ]
    
    # Scripts to check
    scripts = [
        'start_deployment.sh',
        'deploy_to_render.sh',
        'transfer_to_pi.sh',
        'pi_setup_automation.sh'
    ]
    
    # Documentation to check
    docs = [
        'YOUR_LAUNCH_INSTRUCTIONS.md',
        'FULL_SOLUTION_SUMMARY.md',
        'AUTOMATION_GUIDE.md'
    ]
    
    all_good = True
    
    # Check essential files
    print("\n📁 Essential Files:")
    for filepath in essential_files:
        if check_file_exists(filepath):
            print(f"   ✅ {filepath}")
        else:
            print(f"   ❌ {filepath} - MISSING")
            all_good = False
    
    # Check scripts
    print("\n⚙️  Deployment Scripts:")
    for filepath in scripts:
        if check_file_exists(filepath):
            if check_executable(filepath):
                print(f"   ✅ {filepath} - Ready")
            else:
                print(f"   ⚠️  {filepath} - Not executable (run: chmod +x {filepath})")
        else:
            print(f"   ❌ {filepath} - MISSING")
            all_good = False
    
    # Check documentation
    print("\n📚 Key Documentation:")
    for filepath in docs:
        if check_file_exists(filepath):
            print(f"   ✅ {filepath}")
        else:
            print(f"   ❌ {filepath} - MISSING")
            all_good = False
    
    # Check Git repository
    print("\n💾 Git Repository:")
    git_files = ['.git', '.git/config']
    for filepath in git_files:
        if check_file_exists(filepath):
            print(f"   ✅ {filepath}")
        else:
            print(f"   ❌ {filepath} - MISSING")
            all_good = False
    
    # Summary
    print("\n" + "=" * 50)
    if all_good:
        print("🎉 ALL SYSTEMS READY FOR LAUNCH!")
        print("\n🚀 To deploy your website:")
        print("   1. Run: ./start_deployment.sh")
        print("   2. Follow the interactive guide")
        print("   3. Your website will be live in 5-10 minutes!")
        print("\n🍓 To setup your Raspberry Pi (after website is live):")
        print("   1. Run: ./transfer_to_pi.sh")
        print("   2. Follow the instructions")
        print("   3. Your Pi will auto-connect to your website!")
        print("\n📖 Read YOUR_LAUNCH_INSTRUCTIONS.md for detailed steps")
        return True
    else:
        print("⚠️  SOME ISSUES FOUND!")
        print("   Please check the missing files above")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)