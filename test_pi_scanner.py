#!/usr/bin/env python3
"""
Test script to verify Pi scanner functionality
"""

import requests
import time
from datetime import datetime

# Configuration
BACKEND_URL = "http://100.104.166.12:8000"  # Your Mac's Tailscale IP
DEVICE_ID = "PI_HIMANSHU_CLASSROOM_01"
CLASSROOM_ID = "ROOM_A_101"
API_KEY = "demo_key_for_testing"

def test_pi_scanner():
    """Test Pi scanner by sending sample data to backend"""
    print("🍓 Testing Pi Scanner Connection...")
    print("=" * 40)
    
    # Test data - simulating what the Pi scanner would send
    # Using Himanshu's actual registered MAC address
    test_payload = {
        "device_id": DEVICE_ID,
        "classroom_id": CLASSROOM_ID,
        "mac_addresses": ["60:ff:9e:3c:dd:28", "b8:27:eb:12:34:56"],
        "bluetooth_ids": ["LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29"],
        "rfid_tag": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "api_key": API_KEY,
        "device_details": {
            "60:ff:9e:3c:dd:28": {
                "name": "Himanshu's Laptop",
                "type": "Network Device",
                "manufacturer": "🎯 HIMANSHU'S DEVICE"
            },
            "b8:27:eb:12:34:56": {
                "name": "Raspberry Pi",
                "type": "Network Device",
                "manufacturer": "Raspberry Pi Foundation"
            }
        }
    }
    
    try:
        print(f"📡 Sending test data to {BACKEND_URL}/api/attendance")
        response = requests.post(
            f"{BACKEND_URL}/api/attendance",
            json=test_payload,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Test successful!")
            print(f"   Message: {result.get('message', 'Success')}")
            print(f"   Students detected: {len(result.get('students_detected', []))}")
            if result.get('students_detected'):
                print(f"   Student IDs: {result['students_detected']}")
                print(f"   🎯 🎉 HIMANSHU DETECTED!")
            else:
                print("   No students detected - check if class is active")
        else:
            print(f"❌ Server error: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        print(f"   Check if backend is running at: {BACKEND_URL}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    print("🍓 Smart Attendance Pi Scanner Test")
    print("=" * 40)
    test_pi_scanner()