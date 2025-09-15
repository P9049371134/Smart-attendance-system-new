#!/usr/bin/env python3
"""
Test script to check attendance records
"""

import requests
import time
from datetime import datetime

# Configuration
BACKEND_URL = "http://100.104.166.12:8000"

def check_attendance_records():
    """Check attendance records in the system"""
    print("🔍 Checking attendance records...")
    print("=" * 40)
    
    try:
        # Check dashboard stats
        response = requests.get(f"{BACKEND_URL}/api/dashboard/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"📊 Dashboard Stats:")
            print(f"   Total Students: {stats['total_students']}")
            print(f"   Present Today: {stats['present_today']}")
            print(f"   Absent Today: {stats['absent_today']}")
            print(f"   Attendance Rate: {stats['attendance_rate']}%")
            print(f"   Recent Detections: {stats['recent_detections']}")
        else:
            print(f"❌ Error getting dashboard stats: {response.status_code}")
            
        # Check student overview
        response = requests.get(f"{BACKEND_URL}/api/dashboard/students")
        if response.status_code == 200:
            students = response.json()
            print(f"\n👥 Student Attendance Overview:")
            for student in students:
                print(f"   {student['student_name']}:")
                print(f"     - Attendance Rate: {student['attendance_rate']}%")
                print(f"     - Present Classes: {student['attended_classes']}/{student['total_classes']}")
                print(f"     - Status Today: {student['status_today']}")
                print(f"     - Devices Registered: {student['devices_registered']}")
        else:
            print(f"❌ Error getting student overview: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    check_attendance_records()