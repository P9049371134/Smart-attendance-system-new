#!/usr/bin/env python3
"""
Simple test script to verify Pi can connect to backend
"""

import requests
import json
from datetime import datetime

# Backend URL
BACKEND_URL = "http://100.104.166.12:8000"

def test_backend_connection():
    """Test connection to backend"""
    try:
        response = requests.get(f"{BACKEND_URL}/", timeout=5)
        if response.status_code == 200:
            print("✅ Backend connection successful")
            data = response.json()
            print(f"   Message: {data.get('message')}")
            return True
        else:
            print(f"❌ Backend returned {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to backend: {e}")
        return False

def test_attendance_endpoint():
    """Test the attendance endpoint"""
    # Test payload
    payload = {
        "device_id": "TEST_PI",
        "classroom_id": "ROOM_A_101",
        "mac_addresses": ["60:ff:9e:3c:dd:28"],
        "bluetooth_ids": ["LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29"],
        "rfid_tag": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "api_key": "demo_key_for_testing",
        "device_details": {
            "60:ff:9e:3c:dd:28": {
                "name": "Himanshu's Laptop",
                "type": "laptop"
            }
        }
    }
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/attendance",
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Attendance endpoint working")
            print(f"   Message: {result.get('message')}")
            print(f"   Students detected: {result.get('students_detected')}")
            return True
        else:
            print(f"❌ Attendance endpoint error: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Attendance endpoint error: {e}")
        return False

if __name__ == "__main__":
    print("Testing Pi to Backend Connection...")
    print("=" * 40)
    
    if test_backend_connection():
        print()
        test_attendance_endpoint()
    
    print("\nTest completed.")