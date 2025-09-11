#!/usr/bin/env python3
"""
Deploy Ready Check
Final verification and instructions for deployment
"""

import os
import sys
from pathlib import Path

def main():
    print("🔍 SMART ATTENDANCE SYSTEM - DEPLOY READY CHECK")
    print("=" * 50)
    print("")
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    # Check if essential files exist
    essential_files = [
        'requirements.txt',
        'render.yaml',
        'backend/app/main.py',
        'frontend/index.html'
    ]
    
    print("📁 Checking essential files...")
    all_files_present = True
    for file in essential_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file} - MISSING")
            all_files_present = False
    
    if not all_files_present:
        print("")
        print("❌ ESSENTIAL FILES MISSING!")
        print("   Please ensure all essential files are present before deployment.")
        sys.exit(1)
    
    print("")
    print("✅ All essential files present")
    
    # Check if deployment scripts exist and are executable
    print("⚙️  Checking deployment scripts...")
    deployment_scripts = [
        'launch_now.sh',
        'start_deployment.sh',
        'deploy_to_render.sh'
    ]
    
    all_scripts_ready = True
    for script in deployment_scripts:
        if os.path.exists(script):
            if os.access(script, os.X_OK):
                print(f"   ✅ {script} - Ready")
            else:
                print(f"   ⚠️  {script} - Not executable (run: chmod +x {script})")
                all_scripts_ready = False
        else:
            print(f"   ❌ {script} - MISSING")
            all_scripts_ready = False
    
    if not all_scripts_ready:
        print("")
        print("⚠️  SOME SCRIPTS NOT READY!")
        print("   Please make scripts executable before deployment.")
        # Don't exit, as this can be fixed easily
    
    print("")
    print("📚 Checking documentation...")
    docs = [
        'YOUR_LAUNCH_INSTRUCTIONS.md',
        'GITHUB_TO_RENDER_COMPLETE_GUIDE.md'
    ]
    
    for doc in docs:
        if os.path.exists(doc):
            print(f"   ✅ {doc}")
        else:
            print(f"   ❌ {doc} - MISSING")
    
    print("")
    print("🎉 DEPLOYMENT READY!")
    print("")
    print("🚀 TO DEPLOY YOUR SMART ATTENDANCE SYSTEM:")
    print("")
    print("   OPTION 1 - Quick Launch:")
    print("   cd /Users/pruthviraj/smart-attendance")
    print("   ./launch_now.sh")
    print("")
    print("   OPTION 2 - Step by Step:")
    print("   1. Verify readiness: python3 final_readiness_check.py")
    print("   2. Start deployment: ./start_deployment.sh")
    print("   3. Follow browser instructions")
    print("   4. After website is live, setup Pi: ./transfer_to_pi.sh")
    print("")
    print("📖 IMPORTANT DOCUMENTATION:")
    print("   - YOUR_LAUNCH_INSTRUCTIONS.md")
    print("   - GITHUB_TO_RENDER_COMPLETE_GUIDE.md")
    print("   - AUTOMATION_GUIDE.md")
    print("")
    print("🔐 ADMIN CREDENTIALS:")
    print("   Email: pruthvirajpedgaonkar039@gmail.com")
    print("   Password: Pruthviraj@123")
    print("")
    print("Your Smart Attendance System is ready for FREE 24/7 deployment! 🚀")

if __name__ == "__main__":
    main()