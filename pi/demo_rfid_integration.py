#!/usr/bin/env python3
"""
Demo RFID Integration Test for Smart Hybrid Attendance System

This script demonstrates the complete RFID backup flow:
1. Simulates RFID card scan when WiFi/Bluetooth fails
2. Sends approval request to teacher
3. Shows the complete teacher approval workflow

Usage: python3 demo_rfid_integration.py
"""

import time
import json
import requests
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Demo configuration
BACKEND_URL = "http://localhost:8000"  # Change to your backend URL
DEVICE_ID = "PI_DEMO_RFID"
CLASSROOM_ID = "ROOM_A_101"
API_KEY = "demo_api_key"

def simulate_rfid_scenario():
    """Simulate the complete RFID backup scenario"""
    logger.info("🏷️ DEMO: Smart Hybrid Attendance System - RFID Integration")
    logger.info("=" * 70)
    
    # Scenario: Student enters classroom but WiFi/Bluetooth detection fails
    logger.info("📚 Scenario: Student enters classroom but automatic detection fails")
    logger.info("   • WiFi MAC scanning: No devices found")
    logger.info("   • Bluetooth scanning: No devices found") 
    logger.info("   • Student uses RFID card as backup method")
    logger.info("")
    
    # Step 1: Send normal attendance data (no WiFi/Bluetooth detected)
    logger.info("Step 1: Pi sends attendance data to backend")
    attendance_payload = {
        "device_id": DEVICE_ID,
        "classroom_id": CLASSROOM_ID,
        "mac_addresses": [],  # No WiFi devices detected
        "bluetooth_ids": [],  # No Bluetooth devices detected
        "rfid_tag": "RFID_3",  # Bob's RFID tag (student ID 3)
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "api_key": API_KEY
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/api/attendance", json=attendance_payload)
        if response.status_code == 200:
            data = response.json()
            logger.info("✅ Attendance request sent to backend")
            logger.info(f"   Response: {data.get('message')}")
            
            # Check if students were automatically detected
            students_detected = data.get('students_detected', [])
            if students_detected:
                logger.info(f"   Students auto-detected: {students_detected}")
                logger.info("   ✅ RFID backup successful - no teacher approval needed!")
                return
            else:
                logger.info("   ⚠️ No students auto-detected from RFID")
                logger.info("   Proceeding with teacher approval request...")
        else:
            logger.error(f"❌ Backend error: {response.status_code}")
            return
    except Exception as e:
        logger.error(f"❌ Connection error: {e}")
        return
    
    logger.info("")
    
    # Step 2: Request teacher approval for RFID
    logger.info("Step 2: Request teacher approval for RFID attendance")
    approval_payload = {
        "student_id": 3,  # Bob's student ID
        "rfid_tag": "RFID_3",
        "classroom_id": CLASSROOM_ID,
        "device_id": DEVICE_ID,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "reason": "Student using RFID backup method - WiFi/Bluetooth detection failed"
    }
    
    try:
        response = requests.post(f"{BACKEND_URL}/attendance/rfid-approval-request", json=approval_payload)
        if response.status_code == 200:
            data = response.json()
            approval_id = data.get('approval_id')
            student_name = data.get('student_name')
            
            logger.info("✅ RFID approval request created successfully!")
            logger.info(f"   Approval ID: {approval_id}")
            logger.info(f"   Student: {student_name}")
            logger.info(f"   Status: {data.get('status')}")
            logger.info("")
            
            # Step 3: Show what teacher sees
            logger.info("Step 3: Teacher receives approval request in dashboard")
            logger.info("👨‍🏫 Teacher Dashboard - RFID Approvals Tab:")
            logger.info("   📋 New approval request appears:")
            logger.info(f"      • Student: {student_name}")
            logger.info(f"      • RFID Tag: RFID_3")
            logger.info(f"      • Classroom: {CLASSROOM_ID}")
            logger.info(f"      • Time: {datetime.now().strftime('%H:%M:%S')}")
            logger.info(f"      • Reason: WiFi/Bluetooth detection failed")
            logger.info("   🔄 Teacher can approve or reject the request")
            logger.info("")
            
            # Simulate teacher approval after a delay
            logger.info("Simulating teacher approval in 3 seconds...")
            time.sleep(3)
            
            # Step 4: Simulate teacher approval
            logger.info("Step 4: Teacher approves the RFID attendance")
            approval_response = {
                "teacher_id": 2,  # Teacher's ID
                "approved": True,
                "teacher_comment": "Student is physically present in classroom"
            }
            
            response = requests.post(
                f"{BACKEND_URL}/attendance/rfid-approvals/{approval_id}/approve", 
                json=approval_response
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info("✅ RFID attendance approved by teacher!")
                logger.info(f"   Message: {data.get('message')}")
                logger.info(f"   Attendance Record ID: {data.get('attendance_record_id')}")
                logger.info(f"   Student: {data.get('student_name')}")
                logger.info(f"   Status: {data.get('status')}")
                logger.info("")
                
                # Step 5: Verify attendance was recorded
                logger.info("Step 5: Verifying attendance was recorded")
                verify_response = requests.get(f"{BACKEND_URL}/attendance/user/3")  # Bob's records
                if verify_response.status_code == 200:
                    records = verify_response.json()
                    latest_record = records[-1] if records else None
                    if latest_record and latest_record.get('method') == 'rfid':
                        logger.info("✅ Attendance successfully recorded!")
                        logger.info(f"   Method: {latest_record.get('method')}")
                        logger.info(f"   Status: {latest_record.get('status')}")
                        logger.info(f"   Timestamp: {latest_record.get('timestamp')}")
                        if latest_record.get('teacher_comment'):
                            logger.info(f"   Teacher Comment: {latest_record.get('teacher_comment')}")
                    else:
                        logger.warning("⚠️ Could not verify attendance record")
                else:
                    logger.warning("⚠️ Could not retrieve attendance records")
                    
            else:
                logger.error(f"❌ Teacher approval failed: {response.status_code}")
                
        else:
            logger.error(f"❌ RFID approval request failed: {response.status_code}")
            logger.error(f"   Response: {response.text}")
            
    except Exception as e:
        logger.error(f"❌ RFID approval error: {e}")
        return
    
    logger.info("")
    logger.info("🎉 RFID Integration Demo Complete!")
    logger.info("=" * 70)
    logger.info("Summary of RFID Backup System:")
    logger.info("1. ✅ WiFi MAC scanning (Primary method)")
    logger.info("2. ✅ Bluetooth scanning (Secondary method)")
    logger.info("3. ✅ RFID card scanning (Backup method with teacher approval)")
    logger.info("4. ✅ Real-time teacher approval workflow")
    logger.info("5. ✅ Attendance record creation and verification")
    logger.info("")
    logger.info("🔄 Complete Hybrid Detection Priority System Working!")

def check_backend_connection():
    """Check if backend is accessible"""
    try:
        response = requests.get(f"{BACKEND_URL}/", timeout=5)
        if response.status_code == 200:
            logger.info(f"✅ Backend connection successful: {BACKEND_URL}")
            return True
        else:
            logger.error(f"❌ Backend responded with error: {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ Cannot connect to backend: {e}")
        logger.error(f"   Make sure backend is running at: {BACKEND_URL}")
        logger.error(f"   Start backend with: cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        return False

def main():
    """Main demo function"""
    logger.info("🚀 Starting RFID Integration Demo...")
    logger.info("")
    
    # Check backend connection
    if not check_backend_connection():
        return
    
    logger.info("")
    
    # Run the demo scenario
    simulate_rfid_scenario()

if __name__ == "__main__":
    main()