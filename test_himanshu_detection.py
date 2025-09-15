#!/usr/bin/env python3
"""
Test script to simulate Pi scanner sending Himanshu's registered device
"""

import requests
import json
from datetime import datetime

# Backend URL
BACKEND_URL = "http://localhost:8000"

def test_himanshu_attendance():
    """Test submitting attendance data for Himanshu's registered devices"""
    
    # Current timestamp
    timestamp = datetime.utcnow().isoformat() + "Z"
    
    # Himanshu's registered devices
    payload = {
        "device_id": "PI_HIMANSHU_CLASSROOM_01",
        "classroom_id": "ROOM_A_101",
        "mac_addresses": ["60:ff:9e:3c:dd:28"],  # Himanshu's registered MAC address
        "bluetooth_ids": ["LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29"],  # Himanshu's registered Bluetooth ID
        "rfid_tag": None,
        "timestamp": timestamp,
        "api_key": "demo_key_for_testing",
        "device_details": {
            "60:ff:9e:3c:dd:28": {
                "name": "Himanshu's Laptop",
                "type": "laptop",
                "manufacturer": "🎯 HIMANSHU'S DEVICE"
            },
            "LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29": {
                "name": "Himanshu's Laptop Bluetooth",
                "type": "bluetooth"
            }
        }
    }
    
    print("Sending attendance data for Himanshu's registered devices...")
    print(f"Timestamp: {timestamp}")
    print(f"MAC Address: 60:ff:9e:3c:dd:28")
    print(f"Bluetooth ID: LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29")
    print()
    
    try:
        # Send to backend
        response = requests.post(
            f"{BACKEND_URL}/api/attendance",
            json=payload,
            timeout=10
        )
        
        print(f"Response Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("✅ Success!")
            print(json.dumps(result, indent=2))
            
            # Check if Himanshu was detected
            students_detected = result.get('students_detected', [])
            print(f"\nStudents detected: {students_detected}")
            
            if students_detected:
                print("🎉 Himanshu's attendance should have been recorded!")
            else:
                print("⚠️ No students were detected. Let's check why...")
                
                # Check class validation info
                class_info = result.get('class_info', {})
                print(f"Class Info: {json.dumps(class_info, indent=2)}")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_himanshu_attendance()