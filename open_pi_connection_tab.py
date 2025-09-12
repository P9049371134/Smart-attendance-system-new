#!/usr/bin/env python3
"""
Script to open the Raspberry Pi Connection Features tab in the browser
"""

import webbrowser
import time
import subprocess
import sys

def open_pi_connection_tab():
    """Open the Raspberry Pi Connection Features tab in the browser"""
    print("🍓 Opening Raspberry Pi Connection Features Tab")
    print("=" * 50)
    
    # URL for the Pi Connection Features tab
    url = "http://localhost:5173"
    
    print("🌐 Opening browser to:", url)
    print("📝 Please follow these steps:")
    print("   1. Log in as admin with:")
    print("      Email: pruthvirajpedgaonkar039@gmail.com")
    print("      Password: Pruthviraj@123")
    print("   2. Look for the 'Raspberry Pi Connection Features' tab")
    print("   3. Click on it to access the Pi connection interface")
    print()
    
    # Try to open in default browser
    try:
        webbrowser.open(url)
        print("✅ Browser opened successfully!")
    except Exception as e:
        print(f"❌ Failed to open browser automatically: {e}")
        print("💡 Please manually open your browser and go to:", url)
    
    print()
    print("💡 Tips if you don't see the tab:")
    print("   - Hard refresh the page (Ctrl+F5 or Cmd+Shift+R)")
    print("   - Try opening in an incognito/private window")
    print("   - Make sure you're logged in as an admin user")
    print("   - Check that both backend and frontend services are running")

if __name__ == "__main__":
    open_pi_connection_tab()