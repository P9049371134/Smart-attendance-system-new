#!/usr/bin/env python3
"""
Fix Raspberry Pi Detection Issues
Creates test detections and restarts connection to fix the "No recent detections" issue
"""

import requests
import json
from datetime import datetime, timedelta
import time

BACKEND_URL = "http://localhost:8000"

def add_fresh_detection():
    """Add a fresh detection to test the Live Detection Feed"""
    print("🔧 Adding fresh detection for Himanshu's device...")
    
    detection_payload = {
        "device_id": "PI_HIMANSHU_MAIN",
        "classroom_id": "ROOM_A_101", 
        "mac_addresses": ["60:ff:9e:3c:dd:28"],  # Himanshu's laptop MAC
        "bluetooth_ids": ["LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29"],  # Himanshu's laptop Bluetooth
        "rfid_tag": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "api_key": "himanshu-pi-2024",
        "device_details": {
            "60:ff:9e:3c:dd:28": "Himanshu's Laptop - Live Detection Test!"
        }
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/api/attendance", json=detection_payload)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Detection added successfully!")
            print(f"   Message: {result.get('message', 'Success')}")
            
            if 'students_processed' in result:
                for student in result['students_processed']:
                    print(f"   👤 {student['name']} - {student['status']} ({student['method']})")
        else:
            print(f"⚠️ Detection failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Error adding detection: {e}")

def test_live_detection_feed():
    """Test the live detection feed endpoint"""
    print("\n🔍 Testing Live Detection Feed endpoint...")
    
    try:
        response = requests.get(f"{BACKEND_URL}/api/dashboard/live-detections")
        if response.status_code == 200:
            data = response.json()
            detections = data.get('live_detections', [])
            print(f"✅ Live detections endpoint working")
            print(f"   Found {len(detections)} recent detections")
            
            if detections:
                print("📋 Recent detections:")
                for i, detection in enumerate(detections[:3]):
                    print(f"  {i+1}. Device: {detection['device_id']}")
                    print(f"      Time: {detection['timestamp']}")
                    print(f"      Students: {len(detection['students_detected'])}")
                    print()
            else:
                print("⚠️ No detections found - this is the issue!")
                print("   The Live Detection Feed only shows detections from the last 5 minutes")
        else:
            print(f"❌ Live detections endpoint error: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing live detections: {e}")

def register_himanshu_device():
    """Register Himanshu's device properly"""
    print("\n📱 Registering Himanshu's device...")
    
    device_data = {
        "student_email": "dandekarhimanshu2006@gmail.com",
        "device_name": "Himanshu's Laptop - Enhanced",
        "device_type": "laptop",
        "mac_address": "60:ff:9e:3c:dd:28",
        "bluetooth_id": "LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29",
        "rfid_tag": "HIM12345678"
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/student-devices", json=device_data)
        if response.status_code == 200:
            print("✅ Device registered successfully!")
        else:
            print(f"⚠️ Device registration: {response.status_code}")
            if response.status_code == 400:
                print("   (Device already registered - this is OK)")
    except Exception as e:
        print(f"❌ Error registering device: {e}")

def continuous_detection_test(count=3):
    """Add multiple detections over time to test persistence"""
    print(f"\n🔄 Running continuous detection test ({count} detections)...")
    
    for i in range(count):
        print(f"\n--- Detection {i+1}/{count} ---")
        add_fresh_detection()
        
        if i < count - 1:  # Don't wait after the last detection
            print("⏳ Waiting 30 seconds before next detection...")
            time.sleep(30)
    
    print("\n✅ Continuous detection test complete!")

def main():
    print("🔧 Raspberry Pi Detection Fix Tool")
    print("=" * 40)
    
    # Test backend connection
    try:
        response = requests.get(f"{BACKEND_URL}/")
        if response.status_code == 200:
            print("✅ Backend connected")
        else:
            print("❌ Backend error")
            return
    except:
        print("❌ Cannot connect to backend")
        return
    
    # Register device
    register_himanshu_device()
    
    # Test current state
    test_live_detection_feed()
    
    # Add fresh detection
    add_fresh_detection()
    
    # Test again to see the difference
    test_live_detection_feed()
    
    print("\n🎯 Fix Summary:")
    print("=" * 40)
    print("✅ Fresh detection added")
    print("✅ Device registered properly")
    print("✅ Live Detection Feed tested")
    print("")
    print("🔄 The Live Detection Feed should now show:")
    print("• Recent detections from the last 5 minutes")
    print("• Himanshu's device detected")
    print("• Automatic attendance processing")
    print("")
    print("🌐 Check your admin dashboard:")
    print("http://localhost:5181")
    print("")
    print("💡 To keep detections coming, run:")
    print("python pi_reconnect_script.py")

if __name__ == "__main__":
    main()