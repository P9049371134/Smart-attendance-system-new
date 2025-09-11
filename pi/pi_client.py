import time
import random
import requests
from datetime import datetime

BACKEND = "http://127.0.0.1:8000"      # change to your server URL

# Device configuration (normally these would be environment variables)
DEVICE_ID = "PI_20250910_DEMO01"  # This should match a registered device
CLASSROOM_ID = "ROOM_A_101"
API_KEY = "your_device_api_key_here"  # This should be the actual API key from backend

# Demo MAC addresses and Bluetooth IDs (in real Pi, these would be scanned)
REGISTERED_DEVICES = {
    "aa:bb:cc:dd:ee:01": "John Student",
    "aa:bb:cc:dd:ee:02": "Alice Student", 
    "aa:bb:cc:dd:ee:03": "Bob Student",
    "60:ff:9e:3c:dd:28": "Himanshu Dandekar"  # Real student device
}

REGISTERED_BLUETOOTH = {
    "John-iPhone-BT001": "John Student",
    "Alice-Samsung-BT002": "Alice Student",
    "Bob-Laptop-BT003": "Bob Student",
    "60-FF-9E-3C-DD-29": "Himanshu Dandekar"  # Real student Bluetooth ID
}

RFID_CARDS = {
    "RFID_USER_1": "John Student",
    "RFID_USER_3": "Alice Student",
    "RFID_USER_5": "Bob Student"
}

def simulate_wifi_scan():
    """Simulate WiFi MAC address scanning"""
    # Randomly detect some registered devices
    detected = []
    for mac, name in REGISTERED_DEVICES.items():
        if random.random() > 0.3:  # 70% chance of detection
            detected.append(mac)
    return detected

def simulate_bluetooth_scan():
    """Simulate Bluetooth device scanning"""
    # Randomly detect some registered devices
    detected = []
    for bt_id, name in REGISTERED_BLUETOOTH.items():
        if random.random() > 0.4:  # 60% chance of detection
            detected.append(bt_id)
    return detected

def simulate_rfid_scan():
    """Simulate RFID card scan (backup method)"""
    # Occasionally simulate an RFID scan
    if random.random() > 0.8:  # 20% chance
        return random.choice(list(RFID_CARDS.keys()))
    return None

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
            f"{BACKEND}/api/attendance", 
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
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def main():
    print("🚀 Smart Hybrid Attendance Pi Client Started")
    print(f"   Device ID: {DEVICE_ID}")
    print(f"   Classroom: {CLASSROOM_ID}")
    print(f"   Backend: {BACKEND}")
    print("   Scanning for WiFi + Bluetooth + RFID...")
    print("   Press Ctrl+C to stop.\n")
    
    scan_count = 0
    
    try:
        while True:
            scan_count += 1
            print(f"📡 Scan #{scan_count} - {datetime.now().strftime('%H:%M:%S')}")
            
            # Simulate hybrid scanning
            wifi_devices = simulate_wifi_scan()
            bluetooth_devices = simulate_bluetooth_scan()
            rfid_card = simulate_rfid_scan()
            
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
            time.sleep(15)  # Scan every 15 seconds
            
    except KeyboardInterrupt:
        print("\n🛑 Attendance scanning stopped.")
        print("   Goodbye!")

if __name__ == "__main__":
    main()