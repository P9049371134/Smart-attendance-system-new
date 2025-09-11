#!/usr/bin/env python3
"""
Test client to simulate Himanshu's device being detected
This will send attendance data with Himanshu's MAC and Bluetooth ID
so you can see it in the Live Pi Scanner Output
"""

import time
import random
import requests
from datetime import datetime

# Configuration
BACKEND_URL = "http://127.0.0.1:8000"  # Update with your server URL
DEVICE_ID = "PI_CLASSROOM_01"
CLASSROOM_ID = "ROOM_A_101"
API_KEY = "your_device_api_key_here"

# Himanshu's registered device information
HIMANSHU_MAC = "60:ff:9e:3c:dd:28"
HIMANSHU_BLUETOOTH = "60-FF-9E-3C-DD-29"

# Other demo devices for variety
DEMO_DEVICES = {
    "aa:bb:cc:dd:ee:01": "John Student",
    "aa:bb:cc:dd:ee:02": "Alice Student", 
    "aa:bb:cc:dd:ee:03": "Bob Student"
}

DEMO_BLUETOOTH = {
    "John-iPhone-BT001": "John Student",
    "Alice-Samsung-BT002": "Alice Student",
    "Bob-Laptop-BT003": "Bob Student"
}

def simulate_scan_with_himanshu():
    """Simulate scanning that includes Himanshu's device"""
    detected_macs = []
    detected_bluetooth = []
    
    # Always include Himanshu's devices (high detection rate)
    if random.random() > 0.1:  # 90% chance to detect Himanshu's MAC
        detected_macs.append(HIMANSHU_MAC)
    
    if random.random() > 0.2:  # 80% chance to detect Himanshu's Bluetooth
        detected_bluetooth.append(HIMANSHU_BLUETOOTH)
    
    # Sometimes include demo devices
    for mac, name in DEMO_DEVICES.items():
        if random.random() > 0.7:  # 30% chance for demo devices
            detected_macs.append(mac)
    
    for bt_id, name in DEMO_BLUETOOTH.items():
        if random.random() > 0.8:  # 20% chance for demo Bluetooth
            detected_bluetooth.append(bt_id)
    
    return detected_macs, detected_bluetooth

def send_attendance_data(mac_addresses, bluetooth_ids, rfid_tag=None):
    """Send hybrid attendance data to backend"""
    payload = {
        "device_id": DEVICE_ID,
        "classroom_id": CLASSROOM_ID,
        "mac_addresses": mac_addresses,
        "bluetooth_ids": bluetooth_ids,
        "rfid_tag": rfid_tag,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "api_key": API_KEY
    }
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/attendance", 
            json=payload, 
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Attendance sent successfully!")
            print(f"   Device: {data['device_id']}")
            print(f"   Classroom: {data['classroom_id']}")
            print(f"   Students detected: {len(data['students_detected'])}")
            if data['students_detected']:
                print(f"   Student IDs: {data['students_detected']}")
            print(f"   Detection ID: {data['detection_id']}")
            
            # Highlight if Himanshu was detected
            if HIMANSHU_MAC in mac_addresses:
                print(f"   🎯 HIMANSHU's MAC detected: {HIMANSHU_MAC}")
            if HIMANSHU_BLUETOOTH in bluetooth_ids:
                print(f"   🎯 HIMANSHU's Bluetooth detected: {HIMANSHU_BLUETOOTH}")
                
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def main():
    print("🚀 Testing Himanshu's Device Detection")
    print(f"   Student: dandekarhimanshu2006@gmail.com")
    print(f"   MAC: {HIMANSHU_MAC}")
    print(f"   Bluetooth: {HIMANSHU_BLUETOOTH}")
    print(f"   Backend: {BACKEND_URL}")
    print("   This will simulate Himanshu's device being detected")
    print("   Press Ctrl+C to stop.\n")
    
    scan_count = 0
    
    try:
        while True:
            scan_count += 1
            print(f"📡 Test Scan #{scan_count} - {datetime.now().strftime('%H:%M:%S')}")
            
            # Simulate scanning with focus on Himanshu's device
            wifi_devices, bluetooth_devices = simulate_scan_with_himanshu()
            
            # Occasionally add RFID for demo
            rfid_card = None
            if random.random() > 0.9:  # 10% chance
                rfid_card = "RFID_HIMANSHU_123"
            
            # Log what was detected
            print(f"   WiFi MACs detected: {len(wifi_devices)} - {wifi_devices}")
            print(f"   Bluetooth IDs detected: {len(bluetooth_devices)} - {bluetooth_devices}")
            if rfid_card:
                print(f"   RFID card scanned: {rfid_card}")
            else:
                print(f"   RFID: No scan")
            
            # Send data to backend
            send_attendance_data(wifi_devices, bluetooth_devices, rfid_card)
            print()
            
            # Wait before next scan
            time.sleep(8)  # Faster scanning for testing
            
    except KeyboardInterrupt:
        print("\n🛑 Testing stopped.")
        print("   Check your web dashboard to see the results!")

if __name__ == "__main__":
    main()