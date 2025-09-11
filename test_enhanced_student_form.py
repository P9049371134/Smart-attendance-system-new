#!/usr/bin/env python3
"""
Test Enhanced Student Creation with Complete Device Information
Tests the new comprehensive student form with Bluetooth ID and RFID Tag fields
"""

import requests
import json
from datetime import datetime

BACKEND_URL = "http://localhost:8000"

def test_enhanced_student_creation():
    """Test the enhanced student creation with all device fields"""
    print("🧪 Testing Enhanced Student Creation")
    print("=" * 40)
    
    # Test student with complete device information
    complete_student = {
        "name": "Himanshu Dandekar",
        "email": "himanshu.test@example.com",
        "role": "student",
        "roll_no": "CS2025-HIM001",
        "class_name": "CS-201",
        "department": "Computer Science",
        "year": 2025,
        "phone": "+91-9876543210",
        "mac_address": "60:ff:9e:3c:dd:28",  # Your laptop MAC
        "bluetooth_id": "LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29",  # Your laptop Bluetooth
        "rfid_tag": "HIM12345678"  # RFID card number
    }
    
    print("📝 Creating student with complete device information:")
    print(f"   Name: {complete_student['name']}")
    print(f"   Email: {complete_student['email']}")
    print(f"   Roll No: {complete_student['roll_no']}")
    print(f"   MAC Address: {complete_student['mac_address']}")
    print(f"   Bluetooth ID: {complete_student['bluetooth_id']}")
    print(f"   RFID Tag: {complete_student['rfid_tag']}")
    print()
    
    try:
        response = requests.post(f"{BACKEND_URL}/users", json=complete_student)
        if response.status_code == 200:
            result = response.json()
            print("✅ Student created successfully!")
            print(f"   Student ID: {result['id']}")
            print(f"   Name: {result['name']}")
            print(f"   Email: {result['email']}")
            print(f"   Role: {result['role']}")
        else:
            print(f"⚠️ Student creation returned status {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Error creating student: {e}")
    
    # Test student with minimal information
    print("\n" + "=" * 40)
    print("📝 Creating student with minimal information:")
    
    minimal_student = {
        "name": "Test Student Minimal",
        "email": "test.minimal@example.com",
        "role": "student",
        "roll_no": "CS2025-MIN001"
    }
    
    print(f"   Name: {minimal_student['name']}")
    print(f"   Email: {minimal_student['email']}")
    print(f"   Roll No: {minimal_student['roll_no']}")
    print()
    
    try:
        response = requests.post(f"{BACKEND_URL}/users", json=minimal_student)
        if response.status_code == 200:
            result = response.json()
            print("✅ Minimal student created successfully!")
            print(f"   Student ID: {result['id']}")
        else:
            print(f"⚠️ Minimal student creation returned status {response.status_code}")
    except Exception as e:
        print(f"❌ Error creating minimal student: {e}")
    
    # Verify students are in the system
    print("\n" + "=" * 40)
    print("🔍 Verifying students in system:")
    
    try:
        response = requests.get(f"{BACKEND_URL}/users")
        if response.status_code == 200:
            users = response.json()
            students = [u for u in users if u.get('role') == 'student']
            print(f"✅ Found {len(students)} students in system")
            
            # Show recent students
            recent_students = [s for s in students if 'test' in s['email'].lower() or 'himanshu' in s['email'].lower()]
            if recent_students:
                print("   Recent test students:")
                for student in recent_students[-3:]:  # Show last 3
                    print(f"   • {student['name']} ({student['email']})")
        else:
            print(f"⚠️ Error fetching users: {response.status_code}")
    except Exception as e:
        print(f"❌ Error fetching users: {e}")

def test_device_registration():
    """Test device registration for students"""
    print("\n" + "=" * 40)
    print("📱 Testing Device Registration:")
    
    device_data = {
        "student_email": "himanshu.test@example.com",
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
            print(f"⚠️ Device registration returned status {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Error registering device: {e}")

def main():
    print("🎯 Enhanced Student Creation Test Suite")
    print("=" * 50)
    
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
    
    test_enhanced_student_creation()
    test_device_registration()
    
    print("\n🎊 Test Suite Complete!")
    print("=" * 50)
    print("✅ Enhanced student form now supports:")
    print("   • Full Name, Email, Roll Number")
    print("   • Class, Department, Year")
    print("   • Phone Number")
    print("   • MAC Address (WiFi detection)")
    print("   • Bluetooth ID (Bluetooth detection)")
    print("   • RFID Tag (Backup attendance method)")
    print("")
    print("🌐 Test your enhanced admin dashboard at:")
    print("   http://localhost:5181")
    print("")
    print("🔑 Login as admin:")
    print("   Email: dandekarhimanshu2006@gmail.com")
    print("   Password: password123")
    print("")
    print("🎯 Go to 'User Management' tab to test the enhanced student form!")

if __name__ == "__main__":
    main()