#!/usr/bin/env python3
"""
Test script for RFID functionality in the Smart Attendance System
"""

import requests
import json
from datetime import datetime

# Configuration - Update with your actual backend URL
BACKEND_URL = "http://localhost:8000"  # Change this to your actual backend URL
# BACKEND_URL = "http://100.104.166.12:8000"  # Uncomment and use this if on Tailscale

def test_rfid_approval_request():
    """Test the RFID approval request endpoint"""
    print("🧪 Testing RFID Approval Request...")
    
    # Sample RFID approval request
    approval_data = {
        "student_id": 3,  # Bob's ID from demo data
        "rfid_tag": "RFID_123456789",
        "classroom_id": "ROOM_A_101",
        "device_id": "PI_HIMANSHU_MAIN",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "reason": "Testing RFID approval workflow"
    }
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/attendance/rfid-approval-request",
            json=approval_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("✅ RFID approval request successful!")
            print(f"   Approval ID: {data.get('approval_id')}")
            print(f"   Status: {data.get('status')}")
            print(f"   Student: {data.get('student_name')}")
            return data.get('approval_id')
        else:
            print(f"❌ Request failed: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_get_pending_approvals():
    """Test getting pending RFID approvals"""
    print("\n📋 Testing Get Pending Approvals...")
    
    try:
        response = requests.get(f"{BACKEND_URL}/attendance/rfid-approvals/pending")
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("✅ Retrieved pending approvals!")
            print(f"   Count: {data.get('count', 0)}")
            for approval in data.get('pending_approvals', []):
                print(f"   - {approval.get('student_name')} ({approval.get('rfid_tag')})")
        else:
            print(f"❌ Request failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_approve_rfid_attendance(approval_id):
    """Test approving an RFID attendance request"""
    if not approval_id:
        print("\n⚠️  No approval ID provided, skipping approval test")
        return
        
    print(f"\n✅ Testing Approve RFID Attendance (ID: {approval_id})...")
    
    approval_response = {
        "teacher_id": 4,  # Jane Teacher's ID
        "approved": True,
        "teacher_comment": "Test approval - student present in class"
    }
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/attendance/rfid-approvals/{approval_id}/approve",
            json=approval_response,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("✅ RFID attendance approved!")
            print(f"   Message: {data.get('message')}")
            print(f"   Student: {data.get('student_name')}")
            print(f"   Status: {data.get('status')}")
        else:
            print(f"❌ Request failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Main test function"""
    print("🍓 Smart Attendance System - RFID Functionality Test")
    print("=" * 60)
    print(f"Backend URL: {BACKEND_URL}")
    print()
    
    # Test 1: Create RFID approval request
    approval_id = test_rfid_approval_request()
    
    # Test 2: Get pending approvals
    test_get_pending_approvals()
    
    # Test 3: Approve the request
    test_approve_rfid_attendance(approval_id)
    
    print("\n🏁 RFID Functionality Test Complete!")

if __name__ == "__main__":
    main()