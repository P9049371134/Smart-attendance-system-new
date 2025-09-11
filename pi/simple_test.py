#!/usr/bin/env python3

print("🍓 Pi Scanner Test - Step 1")
print("Testing WiFi and Bluetooth scanning...")

import subprocess
import os

# Check if running as root
if os.geteuid() != 0:
    print("❌ Must run as root: sudo python3 scanner.py")
    exit(1)

print("✅ Running as root")

# Test iwlist
try:
    result = subprocess.run(['iwlist', '--version'], capture_output=True, text=True)
    print("✅ iwlist available")
except:
    print("❌ iwlist not found - install with: sudo apt install wireless-tools")

# Test hcitool  
try:
    result = subprocess.run(['hcitool', '--help'], capture_output=True, text=True)
    print("✅ hcitool available")
except:
    print("❌ hcitool not found - install with: sudo apt install bluez")

# Quick WiFi scan test
print("\n📶 Testing WiFi scan...")
try:
    result = subprocess.run(['sudo', 'iwlist', 'wlan0', 'scan'], 
                          capture_output=True, text=True, timeout=10)
    if result.returncode == 0:
        networks = result.stdout.count('Cell ')
        print(f"✅ WiFi scan successful - found {networks} networks")
        
        # Look for Himanshu's device
        if '60:ff:9e' in result.stdout.lower():
            print("🎯 Found device with 60:ff:9e prefix!")
        else:
            print("ℹ️  No 60:ff:9e device found in WiFi scan")
    else:
        print(f"❌ WiFi scan failed: {result.stderr}")
except Exception as e:
    print(f"❌ WiFi scan error: {e}")

# Quick Bluetooth test
print("\n📱 Testing Bluetooth scan...")
try:
    subprocess.run(['sudo', 'hciconfig', 'hci0', 'up'], capture_output=True, timeout=5)
    result = subprocess.run(['sudo', 'hcitool', 'scan'], 
                          capture_output=True, text=True, timeout=15)
    if result.returncode == 0:
        devices = [line for line in result.stdout.split('\n') if ':' in line and len(line) > 17]
        print(f"✅ Bluetooth scan successful - found {len(devices)} devices")
        
        for device in devices:
            print(f"  📱 {device.strip()}")
            if '60:ff:9e' in device.lower():
                print("🎯 Found Himanshu's device via Bluetooth!")
    else:
        print(f"❌ Bluetooth scan failed: {result.stderr}")
except Exception as e:
    print(f"❌ Bluetooth scan error: {e}")

print("\n🎯 Step 1 Test Complete!")
print("If both scans worked, we can proceed to Step 2")