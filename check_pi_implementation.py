#!/usr/bin/env python3
"""
Script to check the Raspberry Pi Connection Features implementation
"""

import os

def check_implementation():
    """Check if the Raspberry Pi Connection Features implementation is correct"""
    print("🔍 Checking Raspberry Pi Connection Features Implementation")
    print("=" * 60)
    
    # Check AdminDashboard.jsx
    admin_dashboard_path = "/Users/pruthviraj/smart-attendance/frontend/src/pages/AdminDashboard.jsx"
    if os.path.exists(admin_dashboard_path):
        with open(admin_dashboard_path, 'r') as f:
            content = f.read()
            
        print("✅ AdminDashboard.jsx file found")
        
        # Check for the tab in navigation
        if "Raspberry Pi Connection Features" in content:
            print("✅ 'Raspberry Pi Connection Features' tab found in navigation")
        else:
            print("❌ 'Raspberry Pi Connection Features' tab NOT found in navigation")
            
        # Check for pi-connection tab routing
        if "pi-connection" in content:
            print("✅ 'pi-connection' tab routing found")
        else:
            print("❌ 'pi-connection' tab routing NOT found")
            
        # Check for PiConnectionManager import
        if "PiConnectionManager" in content:
            print("✅ PiConnectionManager import found")
        else:
            print("❌ PiConnectionManager import NOT found")
    else:
        print("❌ AdminDashboard.jsx file NOT found")
        
    # Check PiConnectionManager.jsx
    pi_manager_path = "/Users/pruthviraj/smart-attendance/frontend/src/components/PiConnectionManager.jsx"
    if os.path.exists(pi_manager_path):
        with open(pi_manager_path, 'r') as f:
            content = f.read()
            
        print("✅ PiConnectionManager.jsx file found")
        
        # Check for updated title
        if "Raspberry Pi Connection Features" in content:
            print("✅ PiConnectionManager title updated correctly")
        else:
            print("❌ PiConnectionManager title NOT updated correctly")
    else:
        print("❌ PiConnectionManager.jsx file NOT found")
        
    print("\n" + "=" * 60)
    print("🔧 Additional troubleshooting steps:")
    print("1. Try clearing your browser cache completely")
    print("2. Try using a different browser")
    print("3. Check if there are any JavaScript errors in the browser console")
    print("4. Make sure you're logged in as an admin user")
    print("5. Restart both backend and frontend services")
    
    print("\n🔄 To restart services:")
    print("   pkill -f 'uvicorn app.main:app'")
    print("   pkill -f 'vite'")
    print("   cd /Users/pruthviraj/smart-attendance/backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    print("   cd /Users/pruthviraj/smart-attendance/frontend && npm run dev")

if __name__ == "__main__":
    check_implementation()