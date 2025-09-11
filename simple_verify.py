#!/usr/bin/env python3
"""
Simple Verification Script
Check if all deployment files are present
"""

import os

def main():
    print("🔍 Smart Attendance System - Simple Deployment Verification")
    print("=" * 55)
    
    # Essential files to check
    files_to_check = [
        'requirements.txt',
        'render.yaml',
        'backend/app/main.py',
        'frontend/index.html',
        '.gitignore',
        'deploy_to_render.sh',
        'start_deployment.sh',
        'FINAL_DEPLOYMENT_SUMMARY.md',
        'RENDER_DEPLOYMENT_STEP_BY_STEP.md',
        'AUTOMATION_GUIDE.md'
    ]
    
    all_good = True
    
    print("\n📁 Checking essential files...")
    for filepath in files_to_check:
        if os.path.exists(filepath):
            print(f"✅ {filepath}")
        else:
            print(f"❌ {filepath} - MISSING")
            all_good = False
    
    # Check if scripts are executable
    print("\n⚙️  Checking executable scripts...")
    scripts = ['deploy_to_render.sh', 'start_deployment.sh']
    for script in scripts:
        if os.path.exists(script):
            if os.access(script, os.X_OK):
                print(f"✅ {script} - Executable")
            else:
                print(f"❌ {script} - NOT EXECUTABLE")
                all_good = False
        else:
            print(f"❌ {script} - MISSING")
            all_good = False
    
    # Summary
    print("\n" + "=" * 55)
    if all_good:
        print("🎉 ALL CHECKS PASSED! Ready for deployment!")
        print("\n🚀 Quick deployment:")
        print("   Run: ./start_deployment.sh")
        print("   Follow the interactive guide")
        print("   Your website will be live in 5-10 minutes!")
    else:
        print("⚠️  SOME CHECKS FAILED!")
        print("   Please check the missing files above")
    
    return all_good

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)