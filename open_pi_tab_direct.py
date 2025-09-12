#!/usr/bin/env python3
"""
Script to directly open the Raspberry Pi Connection Features tab in browser
"""

import webbrowser
import time

def main():
    print("🍓 Opening Raspberry Pi Connection Features Tab Directly")
    print("=" * 60)
    
    # URL with hash to directly navigate to the Pi Connection tab
    url = "http://localhost:5173/#pi-connection"
    
    print("🌐 Opening browser to:", url)
    print("📝 Instructions:")
    print("   1. Log in as admin with:")
    print("      Email: pruthvirajpedgaonkar039@gmail.com")
    print("      Password: Pruthviraj@123")
    print("   2. The 'Raspberry Pi Connection Features' tab should be selected automatically")
    print("   3. If not, click on the 'Raspberry Pi Connection Features' tab manually")
    
    # Open in browser
    webbrowser.open(url)
    
    print("✅ Browser opened successfully!")
    print("💡 If you still don't see the tab:")
    print("   1. Clear browser cache completely")
    print("   2. Try using an incognito/private window")
    print("   3. Try a different browser")
    print("   4. Check browser console for JavaScript errors (F12)")
    print("   5. Make sure both backend and frontend services are running")

if __name__ == "__main__":
    main()