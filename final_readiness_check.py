#!/usr/bin/env python3
"""
Final Readiness Check
Complete verification that everything is ready for launch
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
    print("🔍 SMART ATTENDANCE SYSTEM - FINAL READINESS CHECK")
    print("=" * 55)
    print("")
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    # Essential components to check
    essential_components = {
        "📁 Essential Files": [
            'requirements.txt',
            'render.yaml',
            'backend/app/main.py',
            'frontend/index.html',
            '.gitignore'
        ],
        
        "⚙️  Deployment Scripts": [
            'start_deployment.sh',
            'deploy_to_render.sh',
            'transfer_to_pi.sh',
            'pi_setup_automation.sh',
            'launch_complete_system.sh'
        ],
        
        "📚 Key Documentation": [
            'YOUR_LAUNCH_INSTRUCTIONS.md',
            'FINAL_LAUNCH_GUIDE.md',
            'FULL_SOLUTION_SUMMARY.md',
            'AUTOMATION_GUIDE.md',
            'COMPLETE_LAUNCH_SOLUTION.md'
        ],
        
        "💾 Git Repository": [
            '.git',
            '.git/config'
        ]
    }
    
    all_good = True
    total_checks = 0
    passed_checks = 0
    
    # Check each component category
    for category, files in essential_components.items():
        print(f"{category}:")
        for filepath in files:
            total_checks += 1
            if check_file_exists(filepath):
                if filepath.endswith(('.sh', '.py')) and not filepath.endswith('.md'):
                    if check_executable(filepath):
                        print(f"   ✅ {filepath} - Ready")
                        passed_checks += 1
                    else:
                        print(f"   ⚠️  {filepath} - Not executable (run: chmod +x {filepath})")
                else:
                    print(f"   ✅ {filepath}")
                    passed_checks += 1
            else:
                print(f"   ❌ {filepath} - MISSING")
                all_good = False
    
    # Summary
    print("")
    print("=" * 55)
    print(f"📊 CHECK RESULTS: {passed_checks}/{total_checks} checks passed")
    
    if all_good and passed_checks == total_checks:
        print("🎉 ALL SYSTEMS READY FOR LAUNCH!")
        print("")
        print("🚀 TO LAUNCH YOUR SMART ATTENDANCE SYSTEM:")
        print("   1. Run: ./start_deployment.sh")
        print("   2. Follow the interactive guide")
        print("   3. Your website will be live in 5-10 minutes!")
        print("")
        print("🍓 TO SETUP YOUR RASPBERRY PI (after website is live):")
        print("   1. Run: ./transfer_to_pi.sh")
        print("   2. Follow the instructions in AUTOMATION_GUIDE.md")
        print("")
        print("📖 READ BEFORE LAUNCHING:")
        print("   - YOUR_LAUNCH_INSTRUCTIONS.md")
        print("   - COMPLETE_LAUNCH_SOLUTION.md")
        print("")
        print("Your Smart Attendance System will be live in 10 minutes! 🎉")
        return True
    else:
        print("⚠️  SOME ISSUES FOUND!")
        print("   Please check the missing files above")
        print("   Run this check again after fixing issues:")
        print("   python3 final_readiness_check.py")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)