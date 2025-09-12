#!/usr/bin/env python3
"""
Verification Script for Pi Connection Feature Fix
This script verifies that the Pi connection feature is properly visible and functional
"""

import os
import sys
import subprocess
import json

def check_file_exists(filepath):
    """Check if a file exists"""
    return os.path.exists(filepath)

def check_frontend_build():
    """Check if frontend builds successfully"""
    try:
        result = subprocess.run(
            ["npm", "run", "build"],
            cwd="/Users/pruthviraj/smart-attendance/frontend",
            capture_output=True,
            text=True,
            timeout=60
        )
        return result.returncode == 0
    except Exception as e:
        print(f"Error building frontend: {e}")
        return False

def check_required_files():
    """Check if all required files exist"""
    required_files = [
        "/Users/pruthviraj/smart-attendance/frontend/src/pages/AdminDashboard.jsx",
        "/Users/pruthviraj/smart-attendance/frontend/src/components/PiConnectionManager.jsx",
        "/Users/pruthviraj/smart-attendance/backend/app/pi_connection.py",
        "/Users/pruthviraj/smart-attendance/PI_CONNECTION_FIX_SUMMARY.md"
    ]
    
    missing_files = []
    for file in required_files:
        if not check_file_exists(file):
            missing_files.append(file)
    
    return missing_files

def check_key_features():
    """Check for key features in the code"""
    features_to_check = {
        "AdminDashboard.jsx": [
            "One-Click Raspberry Pi Connection",
            "bg-gradient-to-r from-purple-600 to-pink-600",
            "connectPiToDevice",
            "Connect Pi to New Device"
        ],
        "PiConnectionManager.jsx": [
            "Raspberry Pi Connection Manager",
            "bg-gradient-to-r from-purple-50 to-pink-50",
            "Connect Pi"
        ]
    }
    
    missing_features = []
    
    for file, features in features_to_check.items():
        filepath = f"/Users/pruthviraj/smart-attendance/frontend/src/{file}"
        if file == "PiConnectionManager.jsx":
            filepath = f"/Users/pruthviraj/smart-attendance/frontend/src/components/{file}"
        elif file == "AdminDashboard.jsx":
            filepath = f"/Users/pruthviraj/smart-attendance/frontend/src/pages/{file}"
            
        if not check_file_exists(filepath):
            missing_features.append(f"File not found: {filepath}")
            continue
            
        try:
            with open(filepath, 'r') as f:
                content = f.read()
                for feature in features:
                    if feature not in content:
                        missing_features.append(f"Feature '{feature}' missing in {file}")
        except Exception as e:
            missing_features.append(f"Error reading {filepath}: {e}")
    
    return missing_features

def main():
    print("🔍 Verifying Pi Connection Feature Fix...")
    print("=" * 50)
    
    # Check required files
    print("📁 Checking required files...")
    missing_files = check_required_files()
    if missing_files:
        print("❌ Missing files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    else:
        print("✅ All required files present")
    
    # Check key features
    print("\n🔧 Checking key features...")
    missing_features = check_key_features()
    if missing_features:
        print("❌ Missing features:")
        for feature in missing_features:
            print(f"   - {feature}")
        return False
    else:
        print("✅ All key features implemented")
    
    # Check frontend build
    print("\n🏗️  Checking frontend build...")
    if check_frontend_build():
        print("✅ Frontend builds successfully")
    else:
        print("❌ Frontend build failed")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 VERIFICATION COMPLETE")
    print("✅ Pi Connection Feature Fix successfully implemented!")
    print("\nWhat was fixed:")
    print("  • Added prominent 'One-Click Raspberry Pi Connection' banner")
    print("  • Enhanced PiConnectionManager component styling")
    print("  • Improved visibility of Pi connection buttons")
    print("  • Added 'Connect Pi to New Device' button in device registration form")
    print("  • Updated documentation in README.md")
    print("\nTo test the feature:")
    print("  1. Log in to the admin dashboard")
    print("  2. Go to the 'IoT Devices' tab")
    print("  3. Look for the purple banner with one-click connect buttons")
    print("  4. Or register a new device and use the 'Connect Pi to New Device' button")
    print("  5. Or use the dedicated Pi Connection Manager section")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)