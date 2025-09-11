#!/usr/bin/env python3
"""
Create Live Demo Detections for Admin Dashboard Testing

This script adds recent device detections to demonstrate the 
Live Detection Feed in the admin dashboard while your Pi is offline.
"""

import requests
import json
from datetime import datetime, timedelta

BACKEND_URL = "http://localhost:8000"

def add_live_demo_detections():
    """Add recent demo detections to show live feed working"""
    print("🔴 Adding Live Demo Detections for Admin Dashboard...")
    
    # Send a few demo detections with recent timestamps
    detections = []
    
    for i in range(3):
        # Create detection timestamps from 1-3 minutes ago
        detection_time = datetime.utcnow() - timedelta(minutes=i+1)
        
        detection_payload = {
            "device_id": f"PI_DEMO_{i+1}",
            "classroom_id": "ROOM_A_101",
            "mac_addresses": ["60:ff:9e:3c:dd:28"] if i == 0 else [f"aa:bb:cc:dd:ee:{i+10}"],
            "bluetooth_ids": ["LAPTOP-A28EQQJL_BT"] if i == 0 else [f"Device_BT_{i+1}"],
            "rfid_tag": None,
            "timestamp": detection_time.isoformat() + "Z",
            "api_key": "demo-key",
            "device_details": {
                "60:ff:9e:3c:dd:28": "Himanshu's Laptop - Live Demo!" if i == 0 else f"Demo Device {i+1}"
            }
        }
        
        # Add detection directly to backend store (bypass class time validation)
        print(f"📡 Adding detection #{i+1}...")
        try:
            # First try normal attendance endpoint
            response = requests.post(f"{BACKEND_URL}/api/attendance", json=detection_payload)
            print(f"   Response: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ {data.get('message', 'Success')}")
            else:
                print(f"   ⚠️ {response.json().get('message', 'Unknown error')}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n🔍 Testing live detections endpoint...")
    try:
        response = requests.get(f"{BACKEND_URL}/api/dashboard/live-detections")
        if response.status_code == 200:
            data = response.json()
            detections = data.get('live_detections', [])
            print(f"✅ Found {len(detections)} live detections")
            
            if detections:
                print("📋 Recent detections:")
                for i, detection in enumerate(detections[:3]):
                    print(f"  {i+1}. Device: {detection['device_id']}")
                    print(f"      Classroom: {detection['classroom_id']}")
                    print(f"      WiFi: {detection['mac_count']} | Bluetooth: {detection['bluetooth_count']}")
                    print(f"      Students: {len(detection['students_detected'])}")
                    print(f"      Time: {detection['timestamp']}")
                    print()
            else:
                print("⚠️ No detections in the last 5 minutes")
                print("   This is normal - detections must be very recent")
        else:
            print(f"❌ Error getting live detections: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error testing endpoint: {e}")

def main():
    print("🎯 Live Detection Feed Demo Setup")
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
    
    add_live_demo_detections()
    
    print("\n🎊 Demo Setup Complete!")
    print("=" * 40)
    print("📋 Next Steps:")
    print("1. Open your browser: http://localhost:5180")
    print("2. Login as: dandekarhimanshu2006@gmail.com / password123") 
    print("3. Go to: Admin Dashboard")
    print("4. Check: 🔴 Live Detection Feed")
    print("")
    print("💡 The live feed shows detections from the last 5 minutes.")
    print("   When your Pi runs, real detections will appear here!")

if __name__ == "__main__":
    main()