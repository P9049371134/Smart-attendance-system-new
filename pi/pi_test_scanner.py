#!/usr/bin/env python3
"""
Pi Test Scanner - Quick verification script
==========================================
This script quickly tests Pi capabilities without full scanning
Perfect for initial setup verification
"""

import subprocess
import requests
import json
import sys
from datetime import datetime

# Configuration
BACKEND_URL = "http://100.104.166.12:8000"
TARGET_MAC = "60:ff:9e:3c:dd:28"  # Himanshu's laptop

def print_header(title):
    """Print formatted header"""
    print(f"\n{'='*50}")
    print(f"🍓 {title}")
    print(f"{'='*50}")

def test_system_info():
    """Test basic system information"""
    print_header("System Information")
    
    try:
        # Get Pi model
        with open('/proc/cpuinfo', 'r') as f:
            for line in f:
                if 'Model' in line:
                    print(f"📟 {line.strip()}")
                    break
        
        # Get OS info
        result = subprocess.run(['uname', '-a'], capture_output=True, text=True)
        print(f"💻 OS: {result.stdout.strip()}")
        
        # Get IP addresses
        result = subprocess.run(['hostname', '-I'], capture_output=True, text=True)
        print(f"🌐 IP Addresses: {result.stdout.strip()}")
        
        # Get Tailscale status
        result = subprocess.run(['tailscale', 'ip', '-4'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"🔗 Tailscale IP: {result.stdout.strip()}")
        else:
            print("❌ Tailscale not available")
        
        return True
    except Exception as e:
        print(f"❌ System info error: {e}")
        return False

def test_network_tools():
    """Test if required network tools are available"""
    print_header("Network Tools Check")
    
    tools = {
        'iwlist': 'WiFi scanning',
        'hcitool': 'Bluetooth scanning', 
        'nmap': 'Network scanning',
        'hciconfig': 'Bluetooth configuration'
    }
    
    all_good = True
    for tool, description in tools.items():
        result = subprocess.run(['which', tool], capture_output=True)
        if result.returncode == 0:
            print(f"✅ {tool} - {description}")
        else:
            print(f"❌ {tool} - {description} (MISSING)")
            all_good = False
    
    return all_good

def test_backend_connection():
    """Test backend connectivity"""
    print_header("Backend Connection Test")
    
    try:
        print(f"🌐 Testing connection to: {BACKEND_URL}")
        response = requests.get(f"{BACKEND_URL}/users", timeout=5)
        
        if response.status_code == 200:
            users = response.json()
            print(f"✅ Backend connection successful")
            print(f"📊 Found {len(users)} users in system")
            
            # Look for Himanshu
            himanshu = next((u for u in users if "dandekarhimanshu2006@gmail.com" in u.get("email", "")), None)
            if himanshu:
                print(f"🎯 Target student found: {himanshu['name']}")
            else:
                print("⚠️ Target student not found in system")
            
            return True
        else:
            print(f"❌ Backend returned status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectTimeout:
        print("❌ Connection timeout - backend may be down")
        return False
    except requests.exceptions.ConnectionError:
        print("❌ Connection error - check network connectivity")
        return False
    except Exception as e:
        print(f"❌ Backend connection error: {e}")
        return False

def test_wifi_interface():
    """Test WiFi interface"""
    print_header("WiFi Interface Test")
    
    try:
        # Check if WiFi interface exists
        result = subprocess.run(['iwconfig'], capture_output=True, text=True)
        if 'wlan0' in result.stdout:
            print("✅ WiFi interface (wlan0) detected")
            
            # Try a quick WiFi scan
            print("🔍 Testing WiFi scan capability...")
            result = subprocess.run(['sudo', 'timeout', '10', 'iwlist', 'wlan0', 'scan'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                # Count access points
                ap_count = result.stdout.count('Cell ')
                print(f"✅ WiFi scan successful - found {ap_count} access points")
                
                # Check for target MAC
                if TARGET_MAC in result.stdout.lower():
                    print(f"🎯 TARGET DETECTED: {TARGET_MAC}")
                else:
                    print(f"🔍 Target MAC {TARGET_MAC} not currently visible")
                
                return True
            else:
                print(f"❌ WiFi scan failed: {result.stderr}")
                return False
        else:
            print("❌ WiFi interface (wlan0) not found")
            return False
            
    except Exception as e:
        print(f"❌ WiFi test error: {e}")
        return False

def test_bluetooth_interface():
    """Test Bluetooth interface"""
    print_header("Bluetooth Interface Test")
    
    try:
        # Check Bluetooth status
        result = subprocess.run(['hciconfig'], capture_output=True, text=True)
        if 'hci0' in result.stdout:
            print("✅ Bluetooth interface (hci0) detected")
            
            # Enable Bluetooth
            subprocess.run(['sudo', 'hciconfig', 'hci0', 'up'], timeout=5)
            
            # Try a quick Bluetooth scan
            print("🔵 Testing Bluetooth scan capability...")
            result = subprocess.run(['sudo', 'timeout', '10', 'hcitool', 'scan'], 
                                  capture_output=True, text=True, timeout=15)
            
            if result.returncode == 0:
                device_count = len([line for line in result.stdout.split('\n') 
                                 if ':' in line and line.strip() and 'Scanning' not in line])
                print(f"✅ Bluetooth scan successful - found {device_count} devices")
                
                # Check for target Bluetooth MAC
                target_bt = "60:ff:9e:3c:dd:29"
                if target_bt in result.stdout.lower():
                    print(f"🎯 TARGET BLUETOOTH DETECTED: {target_bt}")
                else:
                    print(f"🔍 Target Bluetooth {target_bt} not currently visible")
                
                return True
            else:
                print(f"❌ Bluetooth scan failed: {result.stderr}")
                return False
        else:
            print("❌ Bluetooth interface (hci0) not found")
            return False
            
    except Exception as e:
        print(f"❌ Bluetooth test error: {e}")
        return False

def test_permissions():
    """Test if we have required permissions"""
    print_header("Permissions Test")
    
    tests = [
        (['sudo', '-n', 'iwlist', '--version'], "WiFi scanning permissions"),
        (['sudo', '-n', 'hcitool', 'dev'], "Bluetooth permissions"),
        (['sudo', '-n', 'nmap', '--version'], "Network scanning permissions")
    ]
    
    all_good = True
    for cmd, description in tests:
        try:
            result = subprocess.run(cmd, capture_output=True, timeout=5)
            if result.returncode == 0:
                print(f"✅ {description}")
            else:
                print(f"❌ {description} - Permission denied")
                all_good = False
        except Exception as e:
            print(f"❌ {description} - Error: {e}")
            all_good = False
    
    return all_good

def run_all_tests():
    """Run all tests and provide summary"""
    print("🍓 Smart Attendance Pi Test Scanner")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tests = [
        ("System Info", test_system_info),
        ("Network Tools", test_network_tools),
        ("Backend Connection", test_backend_connection),
        ("WiFi Interface", test_wifi_interface),
        ("Bluetooth Interface", test_bluetooth_interface),
        ("Permissions", test_permissions)
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except KeyboardInterrupt:
            print("\n🛑 Test interrupted by user")
            sys.exit(1)
        except Exception as e:
            print(f"❌ {test_name} failed with error: {e}")
            results[test_name] = False
    
    # Summary
    print_header("Test Summary")
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\n📊 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Pi is ready for Smart Attendance scanning.")
        return True
    else:
        print("⚠️ Some tests failed. Please address the issues above.")
        return False

if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Test stopped by user")
        sys.exit(1)