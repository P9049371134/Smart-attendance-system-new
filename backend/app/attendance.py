from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime, timedelta, time
from app.users import users_store
from app.devices import verify_device_api_key
from app.class_schedule import validate_class_time_for_attendance

router = APIRouter()

# Device detection data store
device_detections_store: List[Dict] = []
_detection_id = 1

# Student device registry (maps student emails to their MAC addresses and Bluetooth IDs)
student_devices_store: List[Dict] = []
_student_device_id = 1

# A demo in-memory attendance store  
# list of dicts: {id, user_id, timestamp, status, method, duration, mac}
attendance_store: List[Dict] = []
_att_id = 1

class IoTAttendancePayload(BaseModel):
    device_id: str
    classroom_id: str
    mac_addresses: List[str]
    bluetooth_ids: List[str]
    rfid_tag: Optional[str] = None
    timestamp: str
    api_key: str
    device_details: Optional[Dict] = None  # Device names and manufacturer info

class StudentDeviceIn(BaseModel):
    student_email: str
    mac_address: Optional[str] = None
    bluetooth_id: Optional[str] = None
    device_name: str
    device_type: str = "phone"  # phone, laptop, tablet, wearable

class StudentDeviceOut(BaseModel):
    id: int
    student_email: str
    student_name: Optional[str] = None  # For frontend display
    mac_address: Optional[str] = None
    bluetooth_id: Optional[str] = None
    device_name: str
    device_type: str
    registered_at: str

class AttendanceIn(BaseModel):
    user_id: int
    status: str  # "present" or "absent"
    method: Optional[str] = None  # wifi/bluetooth/rfid
    duration_minutes: Optional[int] = None
    mac_address: Optional[str] = None

class AttendanceOut(BaseModel):
    id: int
    user_id: int
    timestamp: str
    status: str
    method: Optional[str] = None
    duration_minutes: Optional[int] = None
    mac_address: Optional[str] = None

# IoT endpoint for Raspberry Pi devices
@router.post("/api/attendance")
def receive_iot_attendance(payload: IoTAttendancePayload):
    """Process attendance data from IoT devices (Raspberry Pi)"""
    global _att_id, _detection_id
    
    try:
        # Step 1: Validate class schedule - "is it class time?"
        schedule_validation = validate_class_time_for_attendance(payload.classroom_id)
        
        if not schedule_validation["is_valid_time"]:
            return {
                "message": "Attendance not processed - outside class time",
                "device_id": payload.device_id,
                "classroom_id": payload.classroom_id,
                "reason": schedule_validation["reason"],
                "schedule_info": schedule_validation,
                "attendance_records": 0,
                "students_detected": []
            }
        
        # For demo purposes, skip device verification
        # In production, uncomment the line below:
        # device = verify_device_api_key(payload.device_id, payload.api_key)
        
        # Store raw detection data with device details
        detection_record = {
            "id": _detection_id,
            "device_id": payload.device_id,
            "classroom_id": payload.classroom_id,
            "mac_addresses": payload.mac_addresses,
            "bluetooth_ids": payload.bluetooth_ids,
            "rfid_tag": payload.rfid_tag,
            "timestamp": payload.timestamp,
            "processed_at": datetime.utcnow().isoformat(),
            "device_details": payload.device_details or {},  # Store device names and info
            "class_info": schedule_validation  # Store class schedule info
        }
        device_detections_store.append(detection_record)
        _detection_id += 1
        
        # Process attendance based on hybrid verification
        attendance_records = process_hybrid_attendance(
            payload.mac_addresses,
            payload.bluetooth_ids,
            payload.rfid_tag,
            payload.classroom_id,
            payload.timestamp,
            schedule_validation  # Pass schedule info for late detection
        )
        
        return {
            "message": "Attendance data processed successfully",
            "device_id": payload.device_id,
            "classroom_id": payload.classroom_id,
            "detection_id": detection_record["id"],
            "attendance_records": len(attendance_records),
            "students_detected": [r["user_id"] for r in attendance_records],
            "class_info": schedule_validation,
            "attendance_status": schedule_validation.get("attendance_status", "on_time")
        }
        
    except Exception as e:
        import traceback
        print(f"Error in IoT attendance processing: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=400, detail=f"Error processing attendance: {str(e)}")

def process_hybrid_attendance(mac_addresses: List[str], bluetooth_ids: List[str], 
                            rfid_tag: Optional[str], classroom_id: str, timestamp: str, 
                            schedule_info: Dict) -> List[Dict]:
    """Process hybrid attendance verification (WiFi + Bluetooth + RFID backup)"""
    global _att_id
    attendance_records = []
    
    # Find students based on device detection
    detected_students = set()
    
    # Check WiFi MAC addresses
    for mac in mac_addresses:
        student_device = next((d for d in student_devices_store if d["mac_address"] == mac), None)
        if student_device:
            student = next((u for u in users_store if u["email"] == student_device["student_email"]), None)
            if student:
                detected_students.add((student["id"], student["email"], "wifi", mac))
    
    # Check Bluetooth IDs
    for bt_id in bluetooth_ids:
        student_device = next((d for d in student_devices_store if d["bluetooth_id"] == bt_id), None)
        if student_device:
            student = next((u for u in users_store if u["email"] == student_device["student_email"]), None)
            if student:
                detected_students.add((student["id"], student["email"], "bluetooth", bt_id))
    
    # Check RFID as backup (if provided)
    if rfid_tag:
        # In a real system, you'd have RFID mappings to students
        # For demo, we'll assume RFID format is "RFID_USER_{user_id}"
        if rfid_tag.startswith("RFID_USER_"):
            try:
                user_id = int(rfid_tag.split("_")[-1])
                student = next((u for u in users_store if u["id"] == user_id), None)
                if student:
                    detected_students.add((student["id"], student["email"], "rfid", rfid_tag))
            except ValueError:
                pass
    
    # Create attendance records for detected students with time-based status
    for user_id, email, method, device_id in detected_students:
        # Check if student already has attendance for today
        # Improved duplicate check to handle timezone differences
        try:
            detection_time = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except:
            detection_time = datetime.fromisoformat(timestamp)
        
        today = detection_time.date()
        
        # More robust duplicate checking - check if student already has attendance record for today
        existing_today = False
        for r in attendance_store:
            try:
                record_date = datetime.fromisoformat(r["timestamp"]).date()
                if r["user_id"] == user_id and record_date == today:
                    existing_today = True
                    break
            except Exception:
                # Skip records with invalid timestamps
                continue
        
        if not existing_today:
            # Determine attendance status based on schedule timing
            attendance_status = "present"  # Default
            late_minutes = 0
            
            if schedule_info.get("is_late_entry", False):
                attendance_status = "late"
                late_minutes = schedule_info.get("minutes_elapsed", 0)
            elif schedule_info.get("attendance_status") == "on_time":
                attendance_status = "on_time"
            
            record = {
                "id": _att_id,
                "user_id": user_id,
                "timestamp": timestamp,
                "status": attendance_status,
                "method": method,
                "duration_minutes": None,
                "mac_address": device_id if method in ["wifi", "bluetooth"] else None,
                "classroom_id": classroom_id,
                "class_code": schedule_info.get("class_code"),
                "late_minutes": late_minutes,
                "detection_time": datetime.utcnow().isoformat()
            }
            attendance_store.append(record)
            attendance_records.append(record)
            _att_id += 1
    
    return attendance_records

# Student device management endpoints
@router.post("/student-devices", response_model=StudentDeviceOut)
def register_student_device(device: StudentDeviceIn):
    """Register a student's device (MAC address, Bluetooth ID)"""
    global _student_device_id
    
    # Verify student exists
    student = next((u for u in users_store if u["email"] == device.student_email), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Check if device already exists
    existing_device = None
    if device.mac_address:
        existing_device = next((d for d in student_devices_store if d["mac_address"] == device.mac_address), None)
    if not existing_device and device.bluetooth_id:
        existing_device = next((d for d in student_devices_store if d["bluetooth_id"] == device.bluetooth_id), None)
    
    if existing_device:
        raise HTTPException(status_code=400, detail="Device already registered")
    
    new_device = {
        "id": _student_device_id,
        "student_email": device.student_email,
        "mac_address": device.mac_address,
        "bluetooth_id": device.bluetooth_id,
        "device_name": device.device_name,
        "device_type": device.device_type,
        "registered_at": datetime.utcnow().isoformat()
    }
    
    student_devices_store.append(new_device)
    _student_device_id += 1
    
    return StudentDeviceOut(**new_device)

@router.get("/student-devices", response_model=List[StudentDeviceOut])
def get_all_student_devices():
    """Get all registered student devices (Admin only)"""
    # Add student name to each device for frontend display
    devices_with_names = []
    for device in student_devices_store:
        student = next((u for u in users_store if u["email"] == device["student_email"]), None)
        device_with_name = {
            **device,
            "student_name": student["name"] if student else "Unknown Student"
        }
        devices_with_names.append(device_with_name)
    
    return devices_with_names

@router.get("/student-devices/{student_email}", response_model=List[StudentDeviceOut])
def get_student_devices(student_email: str):
    """Get all registered devices for a student"""
    devices = [d for d in student_devices_store if d["student_email"] == student_email]
    return [StudentDeviceOut(**device) for device in devices]

# Original attendance endpoints (kept for backward compatibility)
@router.post("/attendance", response_model=dict)
def mark_att(att: AttendanceIn):
    """Mark attendance for a user (manual/legacy method)"""
    global _att_id
    
    # Verify user exists
    user = next((u for u in users_store if u["id"] == att.user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    record = {
        "id": _att_id,
        "user_id": att.user_id,
        "timestamp": datetime.utcnow().isoformat(),
        "status": att.status,
        "method": att.method,
        "duration_minutes": att.duration_minutes,
        "mac_address": att.mac_address
    }
    attendance_store.append(record)
    _att_id += 1
    return {"message": "Attendance marked successfully", "record": record}

@router.get("/attendance/user/{user_id}", response_model=List[AttendanceOut])
def get_user_attendance(user_id: int):
    """Get attendance records for a specific user"""
    user = next((u for u in users_store if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_records = [r for r in attendance_store if r["user_id"] == user_id]
    return [AttendanceOut(**record) for record in user_records]

@router.get("/attendance/class")
def get_class_attendance():
    """Get attendance overview for all users (for teachers)"""
    result = []
    
    for user in users_store:
        if user["role"] != "student":
            continue
            
        user_records = [r for r in attendance_store if r["user_id"] == user["id"]]
        latest_record = max(user_records, key=lambda x: x["timestamp"]) if user_records else None
        
        result.append({
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"]
            },
            "latest": latest_record,
            "total_records": len(user_records),
            "present_count": len([r for r in user_records if r["status"] == "present"]),
            "absent_count": len([r for r in user_records if r["status"] == "absent"])
        })
    
    return {"attendance": result}

@router.get("/attendance/stats/{user_id}")
def get_user_stats(user_id: int):
    """Get attendance statistics for a user"""
    user = next((u for u in users_store if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_records = [r for r in attendance_store if r["user_id"] == user_id]
    present_count = len([r for r in user_records if r["status"] == "present"])
    absent_count = len([r for r in user_records if r["status"] == "absent"])
    total_count = len(user_records)
    
    attendance_rate = (present_count / total_count * 100) if total_count > 0 else 0
    
    return {
        "user_id": user_id,
        "total_records": total_count,
        "present_count": present_count,
        "absent_count": absent_count,
        "attendance_rate": round(attendance_rate, 2)
    }

@router.get("/attendance/analytics/{user_id}")
def get_user_analytics(user_id: int, days: int = 30):
    """Get detailed analytics for a user"""
    user = next((u for u in users_store if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get records for the specified period
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    user_records = [
        r for r in attendance_store 
        if r["user_id"] == user_id and 
        datetime.fromisoformat(r["timestamp"]) >= cutoff_date
    ]
    
    # Group by date
    daily_attendance = {}
    for record in user_records:
        date = datetime.fromisoformat(record["timestamp"]).date().isoformat()
        if date not in daily_attendance:
            daily_attendance[date] = []
        daily_attendance[date].append(record)
    
    # Calculate weekly trends
    weekly_stats = calculate_weekly_trends(user_records)
    
    present_count = len([r for r in user_records if r["status"] == "present"])
    total_count = len(user_records)
    attendance_rate = (present_count / total_count * 100) if total_count > 0 else 0
    
    return {
        "user_id": user_id,
        "period_days": days,
        "total_records": total_count,
        "present_count": present_count,
        "attendance_rate": round(attendance_rate, 2),
        "daily_attendance": daily_attendance,
        "weekly_trends": weekly_stats,
        "low_attendance_alert": attendance_rate < 75
    }

def calculate_weekly_trends(records: List[Dict]) -> List[Dict]:
    """Calculate weekly attendance trends"""
    if not records:
        return []
    
    # Group records by week
    weekly_data = {}
    for record in records:
        date = datetime.fromisoformat(record["timestamp"])
        week_start = date - timedelta(days=date.weekday())
        week_key = week_start.strftime("%Y-W%U")
        
        if week_key not in weekly_data:
            weekly_data[week_key] = {"present": 0, "absent": 0, "week_start": week_start.isoformat()}
        
        if record["status"] == "present":
            weekly_data[week_key]["present"] += 1
        else:
            weekly_data[week_key]["absent"] += 1
    
    # Convert to list and calculate percentages
    weekly_trends = []
    for week_key, data in sorted(weekly_data.items()):
        total = data["present"] + data["absent"]
        percentage = (data["present"] / total * 100) if total > 0 else 0
        
        weekly_trends.append({
            "week": week_key,
            "week_start": data["week_start"],
            "present": data["present"],
            "absent": data["absent"],
            "total": total,
            "attendance_percentage": round(percentage, 2)
        })
    
    return weekly_trends

# Initialize demo student devices
def init_demo_student_devices():
    """Initialize with demo student device registrations"""
    global _student_device_id, student_devices_store
    
    if not student_devices_store:  # Only add if empty
        demo_devices = [
            {
                "student_email": "student@test.com",
                "mac_address": "aa:bb:cc:dd:ee:01",
                "bluetooth_id": "John-iPhone-BT001",
                "device_name": "John's iPhone",
                "device_type": "phone"
            },
            {
                "student_email": "alice@test.com",
                "mac_address": "aa:bb:cc:dd:ee:02",
                "bluetooth_id": "Alice-Samsung-BT002",
                "device_name": "Alice's Samsung",
                "device_type": "phone"
            },
            {
                "student_email": "bob@test.com",
                "mac_address": "aa:bb:cc:dd:ee:03",
                "bluetooth_id": "Bob-Laptop-BT003",
                "device_name": "Bob's Laptop",
                "device_type": "laptop"
            },
            {
                "student_email": "dandekarhimanshu2006@gmail.com",
                "mac_address": "60:ff:9e:3c:dd:28",
                "bluetooth_id": "LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29",
                "device_name": "Himanshu's Laptop",
                "device_type": "laptop"
            }
        ]
        
        for device_data in demo_devices:
            device = {
                "id": _student_device_id,
                **device_data,
                "registered_at": datetime.utcnow().isoformat()
            }
            student_devices_store.append(device)
            _student_device_id += 1

@router.get("/attendance/recent")
def get_recent_detections(limit: int = 20):
    """Get recent device detections for real-time monitoring"""
    try:
        # Sort by timestamp descending and limit results
        recent_detections = sorted(
            device_detections_store, 
            key=lambda x: x.get("timestamp", ""), 
            reverse=True
        )[:limit]
        
        # Format for frontend display
        formatted_detections = []
        for detection in recent_detections:
            formatted_detections.append({
                "id": detection["id"],
                "device_id": detection["device_id"],
                "timestamp": detection["timestamp"],
                "mac_addresses": detection["mac_addresses"],
                "bluetooth_ids": detection["bluetooth_ids"],
                "rfid_tag": detection.get("rfid_tag"),
                "students_detected": len(detection["mac_addresses"]) + len(detection["bluetooth_ids"]),
                "status": "success",
                "device_details": detection.get("device_details", {})
            })
        
        return {"detections": formatted_detections}
        
    except Exception as e:
        print(f"Error getting recent detections: {str(e)}")
        return {"detections": []}

# Time-based Attendance Logic Endpoints
@router.get("/attendance/time-analysis/{classroom_id}")
def analyze_attendance_timing(classroom_id: str, date: Optional[str] = None):
    """Analyze attendance timing patterns for a classroom"""
    target_date = datetime.fromisoformat(date).date() if date else datetime.now().date()
    
    # Get attendance records for the specified date and classroom
    classroom_records = [
        r for r in attendance_store 
        if r.get("classroom_id") == classroom_id and 
        datetime.fromisoformat(r["timestamp"]).date() == target_date
    ]
    
    # Categorize by attendance status
    on_time = [r for r in classroom_records if r.get("status") == "on_time"]
    late = [r for r in classroom_records if r.get("status") == "late"]
    present = [r for r in classroom_records if r.get("status") == "present"]
    
    # Calculate timing statistics
    late_avg_minutes = sum(r.get("late_minutes", 0) for r in late) / len(late) if late else 0
    
    return {
        "classroom_id": classroom_id,
        "date": target_date.isoformat(),
        "total_attendance": len(classroom_records),
        "on_time_count": len(on_time),
        "late_count": len(late),
        "present_count": len(present),
        "on_time_percentage": (len(on_time) / len(classroom_records) * 100) if classroom_records else 0,
        "late_percentage": (len(late) / len(classroom_records) * 100) if classroom_records else 0,
        "average_late_minutes": round(late_avg_minutes, 2),
        "timing_breakdown": {
            "on_time": on_time,
            "late": late,
            "present": present
        }
    }

@router.post("/attendance/manual-late-entry")
def mark_manual_late_entry(entry_data: Dict):
    """Manually mark a student as late entry (Teacher override)"""
    global _att_id
    
    required_fields = ["user_id", "classroom_id", "late_minutes", "reason"]
    for field in required_fields:
        if field not in entry_data:
            raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
    
    user_id = entry_data["user_id"]
    classroom_id = entry_data["classroom_id"]
    late_minutes = entry_data["late_minutes"]
    reason = entry_data["reason"]
    
    # Verify user exists
    user = next((u for u in users_store if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if already marked for today
    today = datetime.now().date()
    existing_today = any(
        r for r in attendance_store 
        if r["user_id"] == user_id and 
        datetime.fromisoformat(r["timestamp"]).date() == today
    )
    
    if existing_today:
        raise HTTPException(status_code=400, detail="Attendance already marked for today")
    
    # Create late entry record
    record = {
        "id": _att_id,
        "user_id": user_id,
        "timestamp": datetime.utcnow().isoformat(),
        "status": "late",
        "method": "manual_teacher_entry",
        "duration_minutes": None,
        "mac_address": None,
        "classroom_id": classroom_id,
        "late_minutes": late_minutes,
        "late_reason": reason,
        "marked_by": "teacher",
        "detection_time": datetime.utcnow().isoformat()
    }
    
    attendance_store.append(record)
    _att_id += 1
    
    return {
        "message": "Late entry marked successfully",
        "record": record,
        "student": {"name": user["name"], "email": user["email"]}
    }

@router.get("/attendance/late-patterns/{user_id}")
def get_user_late_patterns(user_id: int, days: int = 30):
    """Analyze a user's late attendance patterns"""
    user = next((u for u in users_store if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get records for the specified period
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    user_records = [
        r for r in attendance_store 
        if r["user_id"] == user_id and 
        datetime.fromisoformat(r["timestamp"]) >= cutoff_date
    ]
    
    # Filter late records
    late_records = [r for r in user_records if r.get("status") == "late"]
    on_time_records = [r for r in user_records if r.get("status") in ["on_time", "present"]]
    
    # Calculate patterns
    total_classes = len(user_records)
    late_count = len(late_records)
    on_time_count = len(on_time_records)
    
    avg_late_minutes = sum(r.get("late_minutes", 0) for r in late_records) / late_count if late_count else 0
    
    # Group late records by day of week
    late_by_day = {}
    for record in late_records:
        day = datetime.fromisoformat(record["timestamp"]).strftime("%A")
        if day not in late_by_day:
            late_by_day[day] = []
        late_by_day[day].append(record)
    
    return {
        "user_id": user_id,
        "user_name": user["name"],
        "period_days": days,
        "total_classes": total_classes,
        "late_count": late_count,
        "on_time_count": on_time_count,
        "late_percentage": (late_count / total_classes * 100) if total_classes else 0,
        "average_late_minutes": round(avg_late_minutes, 2),
        "late_by_day_of_week": {day: len(records) for day, records in late_by_day.items()},
        "chronic_lateness_alert": late_count > total_classes * 0.3,  # More than 30% late
        "recent_late_records": late_records[-10:] if late_records else []
    }

@router.post("/attendance/grace-period-settings")
def update_grace_period_settings(settings: Dict):
    """Update grace period and timing settings for attendance"""
    # In a real system, these would be stored in database
    # For demo, we'll return the updated settings
    default_settings = {
        "pre_class_grace_minutes": settings.get("pre_class_grace_minutes", 5),
        "late_threshold_minutes": settings.get("late_threshold_minutes", 10),
        "early_leave_threshold_minutes": settings.get("early_leave_threshold_minutes", 10),
        "auto_mark_absent_after_minutes": settings.get("auto_mark_absent_after_minutes", 30),
        "minimum_presence_duration_minutes": settings.get("minimum_presence_duration_minutes", 45)
    }
    
    return {
        "message": "Grace period settings updated successfully",
        "settings": default_settings,
        "updated_at": datetime.utcnow().isoformat()
    }

# Initialize demo data when module loads
init_demo_student_devices()

# Teacher RFID Approval System
# In-memory store for pending RFID approvals
pending_rfid_approvals_store: List[Dict] = []
_approval_id = 1

class RFIDApprovalRequest(BaseModel):
    student_id: int
    rfid_tag: str
    classroom_id: str
    timestamp: str
    device_id: str
    reason: Optional[str] = "Student using RFID backup method"

class RFIDApprovalResponse(BaseModel):
    approval_id: int
    approved: bool
    teacher_id: Optional[int] = None
    teacher_comment: Optional[str] = None
    processed_at: str

@router.post("/attendance/rfid-approval-request")
def request_rfid_approval(request: RFIDApprovalRequest):
    """IoT device requests teacher approval for RFID attendance"""
    global _approval_id
    
    # Validate student exists
    student = next((u for u in users_store if u["id"] == request.student_id), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Check if there's already a pending approval for this student today
    today = datetime.fromisoformat(request.timestamp.replace('Z', '+00:00')).date()
    existing_request = next((
        req for req in pending_rfid_approvals_store 
        if req["student_id"] == request.student_id and 
        datetime.fromisoformat(req["timestamp"]).date() == today and 
        req["status"] == "pending"
    ), None)
    
    if existing_request:
        return {
            "message": "Approval request already exists for this student today",
            "approval_id": existing_request["id"],
            "status": "pending"
        }
    
    # Create new approval request
    approval_request = {
        "id": _approval_id,
        "student_id": request.student_id,
        "student_name": student["name"],
        "student_email": student["email"],
        "rfid_tag": request.rfid_tag,
        "classroom_id": request.classroom_id,
        "device_id": request.device_id,
        "timestamp": request.timestamp,
        "reason": request.reason,
        "status": "pending",
        "created_at": datetime.utcnow().isoformat(),
        "approved_by": None,
        "teacher_comment": None,
        "processed_at": None
    }
    
    pending_rfid_approvals_store.append(approval_request)
    _approval_id += 1
    
    return {
        "message": "RFID approval request created successfully",
        "approval_id": approval_request["id"],
        "status": "pending",
        "student_name": student["name"]
    }

@router.get("/attendance/rfid-approvals/pending")
def get_pending_rfid_approvals():
    """Get all pending RFID approval requests (for teachers)"""
    pending_approvals = [
        req for req in pending_rfid_approvals_store 
        if req["status"] == "pending"
    ]
    
    # Sort by timestamp (most recent first)
    pending_approvals.sort(key=lambda x: x["timestamp"], reverse=True)
    
    return {
        "pending_approvals": pending_approvals,
        "count": len(pending_approvals)
    }

@router.post("/attendance/rfid-approvals/{approval_id}/approve")
def approve_rfid_attendance(approval_id: int, approval_data: Dict):
    """Teacher approves RFID attendance request"""
    global _att_id
    
    # Find the approval request
    approval_request = next((
        req for req in pending_rfid_approvals_store 
        if req["id"] == approval_id
    ), None)
    
    if not approval_request:
        raise HTTPException(status_code=404, detail="Approval request not found")
    
    if approval_request["status"] != "pending":
        raise HTTPException(status_code=400, detail="Approval request already processed")
    
    teacher_id = approval_data.get("teacher_id")
    approved = approval_data.get("approved", True)
    teacher_comment = approval_data.get("teacher_comment", "")
    
    # Update approval request
    approval_request["status"] = "approved" if approved else "rejected"
    approval_request["approved_by"] = teacher_id
    approval_request["teacher_comment"] = teacher_comment
    approval_request["processed_at"] = datetime.utcnow().isoformat()
    
    # If approved, create attendance record
    if approved:
        # Get schedule info for timing context
        schedule_validation = validate_class_time_for_attendance(approval_request["classroom_id"])
        
        attendance_record = {
            "id": _att_id,
            "user_id": approval_request["student_id"],
            "timestamp": approval_request["timestamp"],
            "status": "late" if schedule_validation.get("is_late_entry", False) else "present",
            "method": "rfid",
            "duration_minutes": None,
            "mac_address": None,
            "classroom_id": approval_request["classroom_id"],
            "rfid_tag": approval_request["rfid_tag"],
            "approved_by_teacher": teacher_id,
            "teacher_comment": teacher_comment,
            "late_minutes": schedule_validation.get("minutes_elapsed", 0) if schedule_validation.get("is_late_entry") else 0,
            "detection_time": datetime.utcnow().isoformat()
        }
        
        attendance_store.append(attendance_record)
        _att_id += 1
        
        return {
            "message": "RFID attendance approved and recorded successfully",
            "approval_id": approval_id,
            "attendance_record_id": attendance_record["id"],
            "student_name": approval_request["student_name"],
            "status": attendance_record["status"]
        }
    else:
        return {
            "message": "RFID attendance request rejected",
            "approval_id": approval_id,
            "student_name": approval_request["student_name"],
            "reason": teacher_comment
        }

@router.post("/attendance/rfid-approvals/{approval_id}/reject")
def reject_rfid_attendance(approval_id: int, rejection_data: Dict):
    """Teacher rejects RFID attendance request"""
    return approve_rfid_attendance(approval_id, {
        **rejection_data,
        "approved": False
    })

@router.get("/attendance/rfid-approvals/history")
def get_rfid_approval_history(limit: int = 50):
    """Get history of all RFID approval requests"""
    # Sort by timestamp (most recent first)
    all_approvals = sorted(
        pending_rfid_approvals_store,
        key=lambda x: x["timestamp"],
        reverse=True
    )[:limit]
    
    return {
        "approval_history": all_approvals,
        "count": len(all_approvals)
    }

@router.get("/attendance/rfid-approvals/stats")
def get_rfid_approval_stats():
    """Get statistics about RFID approval requests"""
    total_requests = len(pending_rfid_approvals_store)
    pending_count = len([req for req in pending_rfid_approvals_store if req["status"] == "pending"])
    approved_count = len([req for req in pending_rfid_approvals_store if req["status"] == "approved"])
    rejected_count = len([req for req in pending_rfid_approvals_store if req["status"] == "rejected"])
    
    # Calculate approval rate
    processed_count = approved_count + rejected_count
    approval_rate = (approved_count / processed_count * 100) if processed_count > 0 else 0
    
    return {
        "total_requests": total_requests,
        "pending_count": pending_count,
        "approved_count": approved_count,
        "rejected_count": rejected_count,
        "approval_rate": round(approval_rate, 2),
        "processed_count": processed_count
    }
