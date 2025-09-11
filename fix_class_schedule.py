#!/usr/bin/env python3
"""
Fix Class Schedule Issue - Create Current Time Schedule
This will create a class schedule for the current time so attendance can be processed
"""

import requests
from datetime import datetime, timedelta

BACKEND_URL = "http://localhost:8000"

def get_current_time_schedule():
    """Generate a class schedule for the current time"""
    now = datetime.now()
    
    # Create a schedule that starts 30 minutes ago and ends 30 minutes from now
    start_time = (now - timedelta(minutes=30)).strftime("%H:%M")
    end_time = (now + timedelta(minutes=30)).strftime("%H:%M")
    
    # Get current day name
    day_name = now.strftime('%A').lower()
    
    return {
        "class_id": 1,
        "class_code": "CS-201",
        "day_of_week": day_name,
        "start_time": start_time,
        "end_time": end_time,
        "duration_minutes": 60,
        "classroom_id": "ROOM_A_101",
        "teacher_id": 1,
        "is_active": True
    }

def create_class_schedule():
    """Create a class schedule for the current time"""
    print("📅 Creating class schedule for current time...")
    
    schedule = get_current_time_schedule()
    
    print(f"   Class: {schedule['class_code']}")
    print(f"   Day: {schedule['day_of_week']}")
    print(f"   Time: {schedule['start_time']} - {schedule['end_time']}")
    print(f"   Classroom: {schedule['classroom_id']}")
    
    try:
        response = requests.post(f"{BACKEND_URL}/api/class-schedules", json=schedule)
        if response.status_code == 200:
            print("✅ Class schedule created successfully!")
            return True
        else:
            print(f"⚠️ Schedule creation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error creating schedule: {e}")
        return False

def validate_class_time():
    """Test if class time validation now works"""
    print("\n🔍 Testing class time validation...")
    
    try:
        response = requests.get(f"{BACKEND_URL}/api/class-schedules/validate-attendance/ROOM_A_101")
        if response.status_code == 200:
            data = response.json()
            is_valid = data.get('is_valid_time', False)
            reason = data.get('reason', 'Unknown')
            
            print(f"✅ Validation endpoint working")
            print(f"   Is valid time: {is_valid}")
            print(f"   Reason: {reason}")
            return is_valid
        else:
            print(f"❌ Validation failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Validation error: {e}")
        return False

def test_attendance_with_schedule():
    """Test attendance processing with the new schedule"""
    print("\n📝 Testing attendance processing...")
    
    detection_payload = {
        "device_id": "PI_HIMANSHU_MAIN",
        "classroom_id": "ROOM_A_101",
        "mac_addresses": ["60:ff:9e:3c:dd:28"],
        "bluetooth_ids": ["LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29"],
        "rfid_tag": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "api_key": "himanshu-pi-2024",
        "device_details": {
            "60:ff:9e:3c:dd:28": "Himanshu's Laptop - With Valid Schedule!"
        }
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/api/attendance", json=detection_payload)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Attendance processed successfully!")
            print(f"   Message: {result.get('message')}")
            
            if 'students_processed' in result:
                for student in result['students_processed']:
                    print(f"   👤 {student['name']} - {student['status']} ({student['method']})")
            
            return True
        else:
            print(f"⚠️ Attendance processing failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Attendance processing error: {e}")
        return False

def check_live_detections():
    """Check if live detections now appear"""
    print("\n🔴 Checking Live Detection Feed...")
    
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
                    print(f"      Students: {len(detection['students_detected'])}")
                    print(f"      Time: {detection['timestamp']}")
                    if detection['students_detected']:
                        for student in detection['students_detected']:
                            print(f"         👤 {student['name']} ({student['device_type']})")
                    print()
                return True
            else:
                print("⚠️ Still no detections found")
                return False
        else:
            print(f"❌ Live detections error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Live detections error: {e}")
        return False

def main():
    print("🔧 Class Schedule Fix Tool")
    print("=" * 40)
    print("This will create a class schedule for the current time")
    print("so that attendance detections can be processed properly.")
    print()
    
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
    
    # Step 1: Create class schedule
    if not create_class_schedule():
        print("❌ Failed to create class schedule")
        return
    
    # Step 2: Validate class time
    if not validate_class_time():
        print("⚠️ Class time validation still shows invalid time")
    
    # Step 3: Test attendance processing
    if not test_attendance_with_schedule():
        print("❌ Attendance processing still failing")
        return
    
    # Step 4: Check live detections
    check_live_detections()
    
    print("\n🎯 Class Schedule Fix Complete!")
    print("=" * 40)
    print("✅ Class schedule created for current time")
    print("✅ Attendance processing should now work")
    print("✅ Live Detection Feed should show recent detections")
    print()
    print("🌐 Check your admin dashboard:")
    print("http://localhost:5181")
    print()
    print("The 🔴 Live Detection Feed should now show detections!")

if __name__ == "__main__":
    main()