from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime, timedelta, date
from app.users import users_store
from app.attendance import attendance_store, device_detections_store, student_devices_store
import statistics

router = APIRouter()

class DashboardStats(BaseModel):
    total_students: int
    present_today: int
    absent_today: int
    attendance_rate: float
    total_devices_registered: int
    recent_detections: int

class StudentAttendanceOverview(BaseModel):
    student_id: int
    student_name: str
    student_email: str
    total_classes: int
    attended_classes: int
    attendance_rate: float
    last_seen: Optional[str] = None
    status_today: str  # "present", "absent", "unknown"
    devices_registered: int

class ClassroomStatus(BaseModel):
    classroom_id: str
    students_present: int
    total_students: int
    last_scan: Optional[str] = None
    active_devices: List[str]

class AttendanceTrend(BaseModel):
    date: str
    present_count: int
    total_count: int
    attendance_rate: float

@router.get("/dashboard/stats", response_model=DashboardStats)
def get_dashboard_stats():
    """Get overview statistics for dashboard"""
    try:
        # Get all students
        students = [u for u in users_store if u["role"] == "student"]
        total_students = len(students)
        
        # Get today's attendance - count unique students present today
        today = datetime.utcnow().date()
        students_present_today = set()
        
        # Get all attendance records for today
        today_attendance = []
        for r in attendance_store:
            try:
                record_date = datetime.fromisoformat(r["timestamp"]).date()
                if record_date == today:
                    today_attendance.append(r)
            except Exception:
                # Skip records with invalid timestamps
                continue
        
        # Count unique students who were present today
        for record in today_attendance:
            if record["status"] in ["present", "on_time", "late"]:
                students_present_today.add(record["user_id"])
        
        present_today = len(students_present_today)
        absent_today = total_students - present_today
        
        # Attendance rate should not exceed 100%
        # Count unique students to prevent overcounting
        attendance_rate = min((present_today / total_students * 100) if total_students > 0 else 0, 100.0)
        
        # Device statistics
        total_devices = len(student_devices_store)
        
        # Recent detections (last hour)
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        recent_detections = len([
            d for d in device_detections_store 
            if datetime.fromisoformat(d["timestamp"].replace('Z', '')) > one_hour_ago
        ])
        
        return DashboardStats(
            total_students=total_students,
            present_today=present_today,
            absent_today=absent_today,
            attendance_rate=round(attendance_rate, 2),
            total_devices_registered=total_devices,
            recent_detections=recent_detections
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating dashboard stats: {str(e)}")

@router.get("/dashboard/students", response_model=List[StudentAttendanceOverview])
def get_students_overview():
    """Get attendance overview for all students"""
    try:
        student_overviews = []
        students = [u for u in users_store if u["role"] == "student"]
        today = datetime.utcnow().date()
        
        for student in students:
            # Get student's attendance records
            student_records = [r for r in attendance_store if r["user_id"] == student["id"]]
            
            # Calculate attendance stats - prevent over 100% rates
            total_classes = len(student_records)
            attended_classes = len([r for r in student_records if r["status"] in ["present", "on_time", "late"]])
            # Ensure attendance rate doesn't exceed 100%
            # Additional check to prevent division issues
            if total_classes > 0:
                attendance_rate = min((attended_classes / total_classes * 100), 100.0)
            else:
                attendance_rate = 0.0
            
            # Get last seen
            last_seen = None
            if student_records:
                latest_record = max(student_records, key=lambda x: x["timestamp"])
                last_seen = latest_record["timestamp"]
            
            # Check today's status
            today_record = next((
                r for r in student_records 
                if datetime.fromisoformat(r["timestamp"]).date() == today
            ), None)
            
            status_today = "unknown"
            if today_record:
                status_today = today_record["status"]
            
            # Count registered devices
            devices_count = len([d for d in student_devices_store if d["student_email"] == student["email"]])
            
            student_overviews.append(StudentAttendanceOverview(
                student_id=student["id"],
                student_name=student["name"],
                student_email=student["email"],
                total_classes=total_classes,
                attended_classes=attended_classes,
                attendance_rate=round(attendance_rate, 2),
                last_seen=last_seen,
                status_today=status_today,
                devices_registered=devices_count
            ))
        
        # Sort by attendance rate (lowest first for attention)
        student_overviews.sort(key=lambda x: x.attendance_rate)
        
        return student_overviews
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting students overview: {str(e)}")

@router.get("/dashboard/classroom/{classroom_id}", response_model=ClassroomStatus)
def get_classroom_status(classroom_id: str):
    """Get real-time classroom status"""
    try:
        # Get latest detections for this classroom
        classroom_detections = [
            d for d in device_detections_store 
            if d.get("classroom_id") == classroom_id
        ]
        
        if not classroom_detections:
            return ClassroomStatus(
                classroom_id=classroom_id,
                students_present=0,
                total_students=0,
                last_scan=None,
                active_devices=[]
            )
        
        # Get most recent detection
        latest_detection = max(classroom_detections, key=lambda x: x["timestamp"])
        
        # Count unique active devices
        active_macs = set(latest_detection.get("mac_addresses", []))
        active_bluetooth = set(latest_detection.get("bluetooth_ids", []))
        active_devices = list(active_macs.union(active_bluetooth))
        
        # Count students present (based on registered devices)
        students_present = 0
        for device_id in active_devices:
            # Check if this device belongs to a registered student
            device_record = next((
                d for d in student_devices_store 
                if d.get("mac_address") == device_id or d.get("bluetooth_id") == device_id
            ), None)
            if device_record:
                students_present += 1
        
        # Total students (could be improved with classroom-specific data)
        total_students = len([u for u in users_store if u["role"] == "student"])
        
        return ClassroomStatus(
            classroom_id=classroom_id,
            students_present=students_present,
            total_students=total_students,
            last_scan=latest_detection["timestamp"],
            active_devices=active_devices
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting classroom status: {str(e)}")

@router.get("/dashboard/trends", response_model=List[AttendanceTrend])
def get_attendance_trends(days: int = 7):
    """Get attendance trends for the last N days"""
    try:
        # Get date range
        end_date = datetime.utcnow().date()
        start_date = end_date - timedelta(days=days-1)
        
        trends = []
        current_date = start_date
        
        while current_date <= end_date:
            # Get attendance for this date
            date_records = []
            for r in attendance_store:
                try:
                    record_date = datetime.fromisoformat(r["timestamp"]).date()
                    if record_date == current_date:
                        date_records.append(r)
                except Exception:
                    # Skip records with invalid timestamps
                    continue
            
            # Count unique students present on this date
            students_present = set()
            for record in date_records:
                if record["status"] in ["present", "on_time", "late"]:
                    students_present.add(record["user_id"])
            
            present_count = len(students_present)
            # For trend analysis, we use the total number of students
            total_count = len([u for u in users_store if u["role"] == "student"])
            # Ensure attendance rate doesn't exceed 100%
            if total_count > 0:
                attendance_rate = min((present_count / total_count * 100), 100.0)
            else:
                attendance_rate = 0.0
            
            trends.append(AttendanceTrend(
                date=current_date.isoformat(),
                present_count=present_count,
                total_count=total_count,
                attendance_rate=round(attendance_rate, 2)
            ))
            
            current_date += timedelta(days=1)
        
        return trends
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting attendance trends: {str(e)}")

@router.get("/dashboard/alerts")
def get_attendance_alerts():
    """Get students with low attendance (< 75%)"""
    try:
        alerts = []
        students = [u for u in users_store if u["role"] == "student"]
        
        for student in students:
            # Calculate attendance rate
            student_records = [r for r in attendance_store if r["user_id"] == student["id"]]
            
            if len(student_records) > 0:
                # Count unique attended classes (on_time, late, present)
                attended = len([r for r in student_records if r["status"] in ["present", "on_time", "late"]])
                # Ensure attendance rate doesn't exceed 100%
                if len(student_records) > 0:
                    attendance_rate = min((attended / len(student_records)) * 100, 100.0)
                else:
                    attendance_rate = 0.0
                
                if attendance_rate < 75:
                    alerts.append({
                        "student_id": student["id"],
                        "student_name": student["name"],
                        "student_email": student["email"],
                        "attendance_rate": round(attendance_rate, 2),
                        "total_classes": len(student_records),
                        "attended_classes": attended,
                        "alert_type": "low_attendance",
                        "severity": "high" if attendance_rate < 60 else "medium"
                    })
        
        # Sort by lowest attendance first
        alerts.sort(key=lambda x: x["attendance_rate"])
        
        return {"alerts": alerts}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting alerts: {str(e)}")

@router.get("/dashboard/live-detections")
def get_live_detections(limit: int = 10):
    """Get live device detections for real-time monitoring"""
    try:
        # Get recent detections (last 5 minutes)
        five_minutes_ago = datetime.utcnow() - timedelta(minutes=5)
        
        recent_detections = []
        for d in device_detections_store:
            try:
                # Handle different timestamp formats - normalize to naive datetime
                timestamp_str = d["timestamp"].replace('Z', '') if 'Z' in d["timestamp"] else d["timestamp"]
                detection_time = datetime.fromisoformat(timestamp_str)
                
                # Ensure both datetimes are naive for comparison
                if detection_time.tzinfo is not None:
                    detection_time = detection_time.replace(tzinfo=None)
                if five_minutes_ago.tzinfo is not None:
                    five_minutes_ago = five_minutes_ago.replace(tzinfo=None)
                
                if detection_time > five_minutes_ago:
                    recent_detections.append(d)
            except Exception as e:
                # Skip problematic timestamps
                continue
        
        # Sort by timestamp (newest first)
        recent_detections.sort(key=lambda x: x["timestamp"], reverse=True)
        
        # Limit results
        recent_detections = recent_detections[:limit]
        
        # Format for frontend
        formatted_detections = []
        for detection in recent_detections:
            # Find student names for detected devices
            detected_students = []
            
            for mac in detection.get("mac_addresses", []):
                device = next((d for d in student_devices_store if d.get("mac_address") == mac), None)
                if device:
                    student = next((u for u in users_store if u["email"] == device["student_email"]), None)
                    if student:
                        detected_students.append({
                            "name": student["name"],
                            "email": student["email"],
                            "device_type": "wifi",
                            "device_id": mac
                        })
            
            for bt_id in detection.get("bluetooth_ids", []):
                device = next((d for d in student_devices_store if d.get("bluetooth_id") == bt_id), None)
                if device:
                    student = next((u for u in users_store if u["email"] == device["student_email"]), None)
                    if student:
                        detected_students.append({
                            "name": student["name"],
                            "email": student["email"],
                            "device_type": "bluetooth",
                            "device_id": bt_id
                        })
            
            formatted_detections.append({
                "detection_id": detection["id"],
                "timestamp": detection["timestamp"],
                "device_id": detection["device_id"],
                "classroom_id": detection["classroom_id"],
                "mac_count": len(detection.get("mac_addresses", [])),
                "bluetooth_count": len(detection.get("bluetooth_ids", [])),
                "students_detected": detected_students,
                "device_details": detection.get("device_details", {})
            })
        
        return {
            "live_detections": formatted_detections,
            "last_updated": datetime.utcnow().isoformat(),
            "total_active_devices": sum(d["mac_count"] + d["bluetooth_count"] for d in formatted_detections)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting live detections: {str(e)}")

@router.get("/dashboard/device-status")
def get_device_status():
    """Get status of all registered IoT devices"""
    try:
        # In a real system, this would track device heartbeats
        # For now, we'll use recent detections as a proxy
        
        device_status = []
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        
        # Get unique device IDs from recent detections
        recent_device_ids = set()
        for detection in device_detections_store:
            try:
                timestamp_str = detection["timestamp"].replace('Z', '') if 'Z' in detection["timestamp"] else detection["timestamp"]
                detection_time = datetime.fromisoformat(timestamp_str)
                if detection_time.tzinfo is not None:
                    detection_time = detection_time.replace(tzinfo=None)
                if one_hour_ago.tzinfo is not None:
                    one_hour_ago = one_hour_ago.replace(tzinfo=None)
                    
                if detection_time > one_hour_ago:
                    recent_device_ids.add(detection["device_id"])
            except Exception:
                continue
        
        # For demo, we'll show expected devices
        expected_devices = [
            {
                "device_id": "raspberrypi_classroom_1",
                "device_name": "Raspberry Pi - CS Lab 1",
                "location": "Computer Science Lab 1",
                "status": "online" if "raspberrypi_classroom_1" in recent_device_ids else "offline",
                "last_seen": None,
                "scans_today": 0
            }
        ]
        
        # Update with actual data if available
        for device in expected_devices:
            device_detections = [
                d for d in device_detections_store 
                if d["device_id"] == device["device_id"]
            ]
            
            if device_detections:
                latest = max(device_detections, key=lambda x: x["timestamp"])
                device["last_seen"] = latest["timestamp"]
                
                # Count today's scans
                today = datetime.utcnow().date()
                try:
                    device["scans_today"] = len([
                        d for d in device_detections 
                        if datetime.fromisoformat(d["timestamp"].replace('Z', '')).date() == today
                    ])
                except Exception:
                    device["scans_today"] = 0
        
        return {"devices": expected_devices}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting device status: {str(e)}")

class TimeBasedAttendance(BaseModel):
    student_id: int
    student_name: str
    connected_duration_minutes: int
    first_seen: str
    last_seen: str
    classroom_id: str

@router.get("/dashboard/time-based-attendance")
def get_time_based_attendance():
    """Get time-based attendance showing how long students were connected"""
    try:
        # Get detections from the last hour
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        recent_detections = []
        
        for d in device_detections_store:
            try:
                timestamp_str = d["timestamp"].replace('Z', '') if 'Z' in d["timestamp"] else d["timestamp"]
                detection_time = datetime.fromisoformat(timestamp_str)
                if detection_time.tzinfo is not None:
                    detection_time = detection_time.replace(tzinfo=None)
                if one_hour_ago.tzinfo is not None:
                    one_hour_ago = one_hour_ago.replace(tzinfo=None)
                    
                if detection_time > one_hour_ago:
                    recent_detections.append(d)
            except Exception:
                continue
        
        # Group by student and calculate connection duration
        student_connections = {}
        
        for detection in recent_detections:
            # Find students in this detection
            for mac in detection.get("mac_addresses", []):
                device = next((d for d in student_devices_store if d.get("mac_address") == mac), None)
                if device:
                    student = next((u for u in users_store if u["email"] == device["student_email"]), None)
                    if student:
                        student_key = student["id"]
                        if student_key not in student_connections:
                            student_connections[student_key] = {
                                "student_id": student["id"],
                                "student_name": student["name"],
                                "timestamps": [],
                                "classroom_id": detection.get("classroom_id", "Unknown"),
                                "first_seen": detection["timestamp"],
                                "last_seen": detection["timestamp"]
                            }
                        student_connections[student_key]["timestamps"].append(detection["timestamp"])
                        if detection["timestamp"] < student_connections[student_key]["first_seen"]:
                            student_connections[student_key]["first_seen"] = detection["timestamp"]
                        if detection["timestamp"] > student_connections[student_key]["last_seen"]:
                            student_connections[student_key]["last_seen"] = detection["timestamp"]
        
        # Calculate duration for each student
        time_based_attendance = []
        for student_data in student_connections.values():
            # Calculate duration in minutes
            try:
                first_time = datetime.fromisoformat(student_data["first_seen"].replace('Z', ''))
                last_time = datetime.fromisoformat(student_data["last_seen"].replace('Z', ''))
                duration_minutes = int((last_time - first_time).total_seconds() / 60)
                
                # Ensure duration is not negative
                duration_minutes = max(0, duration_minutes)
                
                time_based_attendance.append(TimeBasedAttendance(
                    student_id=student_data["student_id"],
                    student_name=student_data["student_name"],
                    connected_duration_minutes=duration_minutes,
                    first_seen=student_data["first_seen"],
                    last_seen=student_data["last_seen"],
                    classroom_id=student_data["classroom_id"]
                ))
            except Exception as e:
                # Skip records with invalid timestamps
                continue
        
        # Sort by duration (longest first)
        time_based_attendance.sort(key=lambda x: x.connected_duration_minutes, reverse=True)
        
        return {"time_based_attendance": time_based_attendance}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting time-based attendance: {str(e)}")

# Add some demo data for testing
def add_demo_attendance_data():
    """Add demo attendance data for better dashboard visualization"""
    # Only add if we don't have much data
    if len(attendance_store) < 20:
        # Add some historical attendance data
        students = [u for u in users_store if u["role"] == "student"]
        
        import random
        att_id = 1000  # Start with a high ID to avoid conflicts
        
        for i in range(7):  # Last 7 days
            date = datetime.utcnow() - timedelta(days=i)
            
            for student in students:
                # Simulate varying attendance (some students have lower rates)
                if student["email"] == "dandekarhimanshu2006@gmail.com":
                    # Himanshu has good attendance
                    present = random.random() > 0.1  # 90% attendance
                elif "alice" in student["email"]:
                    # Alice has medium attendance  
                    present = random.random() > 0.3  # 70% attendance
                else:
                    # Others have varying attendance
                    present = random.random() > 0.2  # 80% attendance
                
                record = {
                    "id": att_id,
                    "user_id": student["id"],
                    "timestamp": date.replace(hour=9, minute=0).isoformat(),
                    "status": "present" if present else "absent",
                    "method": "wifi" if present else None,
                    "duration_minutes": None,
                    "mac_address": "60:ff:9e:3c:dd:28" if student["email"] == "dandekarhimanshu2006@gmail.com" and present else None
                }
                
                attendance_store.append(record)
                att_id += 1

# Initialize demo data
add_demo_attendance_data()  # Re-enabled with fixed implementation