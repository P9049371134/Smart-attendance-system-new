#!/usr/bin/env python3
"""
Step 1: Basic Raspberry Pi WiFi & Bluetooth Scanner
Simple version to test Pi scanning capabilities
"""

import time
import subprocess
import re
from datetime import datetime

print("🍓 Raspberry Pi Scanner - Step 1")
print("================================")
print("Testing basic WiFi and Bluetooth scanning...")
print()

def test_wifi_scan():
    """Test WiFi scanning capability"""
    print("📶 Testing WiFi scan...")
    try:
        result = subprocess.run(['sudo', 'iwlist', 'wlan0', 'scan'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            # Count how many networks found
            networks = result.stdout.count('Cell ')
            print(f"   ✅ WiFi scan successful - found {networks} networks")
            
            # Look for any networks with MAC addresses
            mac_matches = re.findall(r'([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})', result.stdout)
            print(f"   📍 Found {len(mac_matches)} MAC addresses")
            
            # Check specifically for Himanshu's device prefix
            himanshu_found = False
            for line in result.stdout.split('\n'):
                if '60:ff:9e' in line.lower():
                    print(f"   🎯 Found potential Himanshu device: {line.strip()}")
                    himanshu_found = True
            
            if not himanshu_found:
                print("   ℹ️  Himanshu's device (60:ff:9e:*) not found in WiFi scan")
                
        else:
            print(f"   ❌ WiFi scan failed: {result.stderr}")
            
    except Exception as e:
        print(f"   ❌ WiFi scan error: {e}")

def test_bluetooth_scan():
    """Test Bluetooth scanning capability"""
    print("📱 Testing Bluetooth scan...")
    try:
        # First check if Bluetooth is up
        subprocess.run(['sudo', 'hciconfig', 'hci0', 'up'], 
                      capture_output=True, timeout=5)
        
        # Quick Bluetooth scan
        result = subprocess.run(['sudo', 'hcitool', 'scan'], 
                              capture_output=True, text=True, timeout=15)
        
        if result.returncode == 0:
            lines = [line.strip() for line in result.stdout.split('\n') if line.strip()]
            devices = [line for line in lines if ':' in line and len(line) > 17]
            
            print(f"   ✅ Bluetooth scan successful - found {len(devices)} devices")
            
            for device in devices[:3]:  # Show first 3 devices
                print(f"     📱 {device}")
                
            # Check for Himanshu's device
            himanshu_found = False
            for device in devices:
                if '60:ff:9e' in device.lower():
                    print(f"   🎯 Found Himanshu's device via Bluetooth: {device}")
                    himanshu_found = True
            
            if not himanshu_found:
                print("   ℹ️  Himanshu's device (60:ff:9e:*) not found in Bluetooth scan")
                
        else:
            print(f"   ❌ Bluetooth scan failed: {result.stderr}")
            
    except Exception as e:
        print(f"   ❌ Bluetooth scan error: {e}")

def check_system():
    """Check if system is ready for scanning"""
    print("🔍 Checking system requirements...")
    
    # Check if running as root
    import os
    if os.geteuid() != 0:
        print("   ❌ Not running as root - use: sudo python3 scanner.py")
        return False
    
    # Check required commands
    commands = ['iwlist', 'hcitool']
    missing = []
    
    for cmd in commands:
        try:
            subprocess.run(['which', cmd], capture_output=True, check=True)
            print(f"   ✅ {cmd} available")
        except:
            print(f"   ❌ {cmd} missing")
            missing.append(cmd)
    
    if missing:
        print("   💡 Install missing tools with:")
        print("      sudo apt update")
        print("      sudo apt install -y wireless-tools bluez")
        return False
    
    return True

def main():
    """Main function for Step 1 testing"""
    
    if not check_system():
        print("\n❌ System not ready. Fix issues above and try again.")
        return
    
    print("\n🚀 Starting Step 1 tests...")
    print("=" * 50)
    
    # Test WiFi scanning
    test_wifi_scan()
    print()
    
    # Test Bluetooth scanning  
    test_bluetooth_scan()
    print()
    
    print("📊 Step 1 Summary:")
    print("   - WiFi scanning: Tested")
    print("   - Bluetooth scanning: Tested")
    print("   - Looking for device: 60:ff:9e:3c:dd:28")
    print()
    print("🎯 Next: If both scans work, we'll move to Step 2")
    print("   (Continuous scanning and backend integration)")

if __name__ == "__main__":
    main()