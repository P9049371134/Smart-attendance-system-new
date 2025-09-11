#!/usr/bin/env python3
"""
Smart Attendance System - Demo Data Generator
=============================================
This script adds comprehensive demo data for testing the Smart Attendance System
"""

import requests
import json
from datetime import datetime, timedelta
import random

# Configuration
BACKEND_URL = "http://localhost:8000"

def add_demo_attendance_data():
    """Add comprehensive demo attendance data"""
    print("🎭 Adding Demo Attendance Data...")
    
    # Get current users
    try:
        response = requests.get(f"{BACKEND_URL}/users")
        if response.status_code != 200:
            print("❌ Cannot connect to backend. Make sure it's running on http://localhost:8000")
            return
        
        users = response.json()
        students = [u for u in users if u["role"] == "student"]
        
        if not students:
            print("❌ No students found. Please create students first.")
            return
        
        print(f"📚 Found {len(students)} students")
        
        # Generate attendance data for the past 30 days
        total_records = 0
        
        for i in range(30):  # Last 30 days
            date = datetime.now() - timedelta(days=i)
            
            # Skip weekends (simulate school days only)
            if date.weekday() >= 5:
                continue
                
            for student in students:
                # Different attendance patterns for different students
                if student["email"] == "dandekarhimanshu2006@gmail.com":
                    # Himanshu has excellent attendance (95%)
                    present_probability = 0.95
                elif "alice" in student["email"]:
                    # Alice has medium attendance (70%)
                    present_probability = 0.70
                elif "bob" in student["email"]:
                    # Bob has poor attendance (60%)
                    present_probability = 0.60
                else:
                    # Others have good attendance (85%)
                    present_probability = 0.85
                
                # Determine if student is present
                is_present = random.random() < present_probability
                
                # Create attendance record
                attendance_data = {
                    "user_id": student["id"],
                    "status": "present" if is_present else "absent",
                    "method": "wifi" if is_present else None,
                    "mac_address": "60:ff:9e:3c:dd:28" if student["email"] == "dandekarhimanshu2006@gmail.com" and is_present else None
                }
                
                try:
                    # Use a mock timestamp for the specific date
                    mock_time = date.replace(hour=9, minute=random.randint(0, 30))
                    
                    # For demo, we'll call the IoT endpoint with simulated data
                    if is_present:
                        iot_data = {
                            "device_id": "raspberrypi_classroom_1",
                            "classroom_id": "CS101",
                            "mac_addresses": [attendance_data.get("mac_address", f"aa:bb:cc:dd:ee:{student['id']:02d}")],
                            "bluetooth_ids": [],
                            "rfid_tag": None,
                            "timestamp": mock_time.isoformat() + "Z",
                            "api_key": "demo_key"
                        }
                        
                        response = requests.post(f"{BACKEND_URL}/api/attendance", json=iot_data)
                        if response.status_code == 200:
                            total_records += 1
                    
                except Exception as e:
                    print(f"Error adding attendance for {student['name']}: {e}")
        
        print(f"✅ Added {total_records} attendance records")
        
    except Exception as e:
        print(f"❌ Error adding demo data: {e}")

def add_demo_device_detections():
    """Add demo device detections for testing live dashboard"""
    print("📡 Adding Demo Device Detections...")
    
    try:
        # Simulate recent device detections
        for i in range(5):
            # Create realistic detection data
            detection_time = datetime.now() - timedelta(minutes=random.randint(1, 30))
            
            # Simulate detection of Himanshu's device and others
            mac_addresses = ["60:ff:9e:3c:dd:28"]  # Himanshu's laptop
            if random.random() > 0.5:
                mac_addresses.append(f"aa:bb:cc:dd:ee:{random.randint(10, 99)}")
            
            bluetooth_ids = []
            if random.random() > 0.3:
                bluetooth_ids.append("60:ff:9e:3c:dd:29")  # Himanshu's Bluetooth
            
            iot_data = {
                "device_id": "raspberrypi_classroom_1",
                "classroom_id": "CS101",
                "mac_addresses": mac_addresses,
                "bluetooth_ids": bluetooth_ids,
                "rfid_tag": None,
                "timestamp": detection_time.isoformat() + "Z",
                "api_key": "demo_key",
                "device_details": {
                    "60:ff:9e:3c:dd:28": {
                        "name": "Himanshu's Laptop",
                        "type": "laptop",
                        "signal": -45
                    }
                }
            }
            
            response = requests.post(f"{BACKEND_URL}/api/attendance", json=iot_data)
            if response.status_code == 200:
                print(f"✅ Added detection #{i+1}")
            else:
                print(f"❌ Failed to add detection #{i+1}: {response.text}")
        
    except Exception as e:
        print(f"❌ Error adding device detections: {e}")

def test_dashboard_endpoints():
    """Test the new dashboard endpoints"""
    print("🧪 Testing Dashboard Endpoints...")
    
    endpoints = [
        "/api/dashboard/stats",
        "/api/dashboard/students",
        "/api/dashboard/live-detections",
        "/api/dashboard/device-status",
        "/api/dashboard/alerts"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{BACKEND_URL}{endpoint}")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ {endpoint} - OK")
                
                # Show some sample data
                if endpoint == "/api/dashboard/stats":
                    stats = data
                    print(f"   📊 {stats['total_students']} students, {stats['present_today']} present today ({stats['attendance_rate']}%)")
                elif endpoint == "/api/dashboard/students":
                    students = data
                    print(f"   👥 {len(students)} student records")
                elif endpoint == "/api/dashboard/live-detections":
                    detections = data.get('live_detections', [])
                    print(f"   📡 {len(detections)} recent detections")
                elif endpoint == "/api/dashboard/alerts":
                    alerts = data.get('alerts', [])
                    print(f"   ⚠️ {len(alerts)} attendance alerts")
                
            else:
                print(f"❌ {endpoint} - Error {response.status_code}")
        except Exception as e:
            print(f"❌ {endpoint} - Exception: {e}")

def show_demo_statistics():
    """Show demo data statistics"""
    print("\n📊 Demo Data Statistics")
    print("=" * 40)
    
    try:
        # Get overall stats
        response = requests.get(f"{BACKEND_URL}/api/dashboard/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"👥 Total Students: {stats['total_students']}")
            print(f"✅ Present Today: {stats['present_today']}")
            print(f"❌ Absent Today: {stats['absent_today']}")
            print(f"📈 Attendance Rate: {stats['attendance_rate']}%")
            print(f"📱 Registered Devices: {stats['total_devices_registered']}")
            print(f"🔍 Recent Detections: {stats['recent_detections']}")
        
        # Get student details
        response = requests.get(f"{BACKEND_URL}/api/dashboard/students")
        if response.status_code == 200:
            students = response.json()
            print(f"\n👨‍🎓 Student Details:")
            for student in students[:5]:  # Show first 5
                print(f"  • {student['student_name']}: {student['attendance_rate']}% ({student['attended_classes']}/{student['total_classes']})")
        
        # Get alerts
        response = requests.get(f"{BACKEND_URL}/api/dashboard/alerts")
        if response.status_code == 200:
            alerts = response.json().get('alerts', [])
            if alerts:
                print(f"\n⚠️ Low Attendance Alerts:")
                for alert in alerts:
                    print(f"  • {alert['student_name']}: {alert['attendance_rate']}% - {alert['severity']} priority")
            else:
                print(f"\n✅ No attendance alerts")
        
    except Exception as e:
        print(f"❌ Error getting statistics: {e}")

def main():
    """Main demo data setup"""
    print("🎭 Smart Attendance System - Demo Data Setup")
    print("=" * 50)
    
    print("\n1. Testing backend connection...")
    try:
        response = requests.get(f"{BACKEND_URL}/")
        if response.status_code == 200:
            print("✅ Backend is running")
        else:
            print("❌ Backend connection failed")
            return
    except:
        print("❌ Cannot connect to backend. Please start it first:")
        print("   cd backend && uvicorn app.main:app --reload")
        return
    
    print("\n2. Adding demo attendance data...")
    add_demo_attendance_data()
    
    print("\n3. Adding demo device detections...")
    add_demo_device_detections()
    
    print("\n4. Testing dashboard endpoints...")
    test_dashboard_endpoints()
    
    print("\n5. Demo data summary...")
    show_demo_statistics()
    
    print("\n🎉 Demo data setup complete!")
    print("\n📋 Next Steps:")
    print("1. Open your browser to: http://localhost:5173")
    print("2. Login as admin@test.com (password: password123)")
    print("3. Explore the enhanced admin dashboard")
    print("4. When your Pi comes online, run the transfer script")
    print("\n✨ Enjoy testing the Smart Attendance System!")

if __name__ == "__main__":
    main()