from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import pandas as pd
import io
import csv
from app.users import users_store, _user_id
from app.attendance import student_devices_store, _student_device_id
from app.classes import classes_store, class_enrollments_store, teacher_assignments_store
from app.devices import devices_store

router = APIRouter()

class BulkStudentUpload(BaseModel):
    name: str
    email: str
    roll_no: str
    class_name: str
    department: str
    year: int
    phone: Optional[str] = None
    mac_address: Optional[str] = None
    bluetooth_id: Optional[str] = None
    rfid_tag: Optional[str] = None

class ClassroomManagement(BaseModel):
    classroom_id: str
    class_name: str
    department: str
    assigned_teacher_email: Optional[str] = None
    capacity: Optional[int] = None
    description: Optional[str] = None

class UserPasswordReset(BaseModel):
    user_id: int
    new_password: Optional[str] = None
    send_email: bool = True

class DeviceRegistration(BaseModel):
    device_id: str
    classroom_id: str
    device_name: str
    location: str
    api_key: str
    status: str = "active"

@router.post("/admin/bulk-upload/students")
async def bulk_upload_students(file: UploadFile = File(...)):
    """Bulk upload students via CSV/Excel file"""
    try:
        # Read file content
        content = await file.read()
        
        if file.filename.endswith('.csv'):
            # Parse CSV
            csv_data = pd.read_csv(io.StringIO(content.decode('utf-8')))
        elif file.filename.endswith(('.xlsx', '.xls')):
            # Parse Excel
            csv_data = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(status_code=400, detail="File must be CSV or Excel format")
        
        # Validate required columns
        required_columns = ['name', 'email', 'roll_no', 'class_name', 'department', 'year']
        missing_columns = [col for col in required_columns if col not in csv_data.columns]
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns: {', '.join(missing_columns)}"
            )
        
        global _user_id, _student_device_id
        created_students = []
        errors = []
        
        for index, row in csv_data.iterrows():
            try:
                # Check if student already exists
                existing_student = next((u for u in users_store if u["email"] == row['email']), None)
                if existing_student:
                    errors.append(f"Row {index + 2}: Student with email {row['email']} already exists")
                    continue
                
                # Create student record
                student_data = {
                    "id": _user_id,
                    "name": str(row['name']),
                    "email": str(row['email']),
                    "role": "student",
                    "student_id": str(row['roll_no']),
                    "class_name": str(row['class_name']),
                    "department": str(row['department']),
                    "year": int(row['year']),
                    "phone": str(row.get('phone', '')) if pd.notna(row.get('phone')) else None,
                    "created_at": datetime.utcnow().isoformat(),
                    "created_by": "bulk_upload"
                }
                
                users_store.append(student_data)
                _user_id += 1
                
                # Register student devices if provided
                if pd.notna(row.get('mac_address')) or pd.notna(row.get('bluetooth_id')):
                    device_data = {
                        "id": _student_device_id,
                        "student_email": str(row['email']),
                        "device_name": f"{row['name']}'s Device",
                        "device_type": "phone",
                        "mac_address": str(row.get('mac_address')) if pd.notna(row.get('mac_address')) else None,
                        "bluetooth_id": str(row.get('bluetooth_id')) if pd.notna(row.get('bluetooth_id')) else None,
                        "registered_at": datetime.utcnow().isoformat()
                    }
                    student_devices_store.append(device_data)
                    _student_device_id += 1
                
                created_students.append({
                    "name": student_data["name"],
                    "email": student_data["email"],
                    "roll_no": student_data["student_id"],
                    "class_name": student_data["class_name"]
                })
                
            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")
        
        return {
            "message": f"Bulk upload completed",
            "created_count": len(created_students),
            "error_count": len(errors),
            "created_students": created_students,
            "errors": errors[:10]  # Limit to first 10 errors
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing bulk upload: {str(e)}")

@router.post("/admin/classrooms")
async def create_classroom(classroom: ClassroomManagement):
    """Create a new classroom"""
    try:
        from app.classes import _class_id
        global _class_id
        
        # Check if classroom already exists
        existing_class = next((c for c in classes_store if c["class_code"] == classroom.classroom_id), None)
        if existing_class:
            raise HTTPException(status_code=400, detail="Classroom ID already exists")
        
        # Find teacher if assigned
        teacher = None
        if classroom.assigned_teacher_email:
            teacher = next((u for u in users_store if u["email"] == classroom.assigned_teacher_email and u["role"] == "teacher"), None)
            if not teacher:
                raise HTTPException(status_code=404, detail="Assigned teacher not found")
        
        # Create classroom
        new_class = {
            "id": _class_id,
            "class_code": classroom.classroom_id,
            "class_name": classroom.class_name,
            "department": classroom.department,
            "semester": "Spring",  # Default
            "year": datetime.now().year,
            "capacity": classroom.capacity,
            "description": classroom.description,
            "created_at": datetime.utcnow().isoformat()
        }
        
        classes_store.append(new_class)
        _class_id += 1
        
        # Assign teacher if provided
        if teacher:
            from app.classes import _assignment_id
            global _assignment_id
            
            assignment = {
                "id": _assignment_id,
                "teacher_id": teacher["id"],
                "class_id": new_class["id"],
                "role": "primary",
                "assigned_at": datetime.utcnow().isoformat()
            }
            teacher_assignments_store.append(assignment)
            _assignment_id += 1
        
        return {
            "message": "Classroom created successfully",
            "classroom": new_class,
            "assigned_teacher": teacher["name"] if teacher else None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating classroom: {str(e)}")

@router.post("/admin/users/{user_id}/reset-password")
async def reset_user_password(user_id: int, reset_data: UserPasswordReset):
    """Reset user password (Admin only)"""
    try:
        # Find user
        user = next((u for u in users_store if u["id"] == user_id), None)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Generate new password if not provided
        import secrets
        import string
        
        new_password = reset_data.new_password
        if not new_password:
            # Generate random password
            alphabet = string.ascii_letters + string.digits
            new_password = ''.join(secrets.choice(alphabet) for _ in range(12))
        
        # In a real system, you would hash the password and update the database
        # For demo, we'll just simulate it
        
        # Mock email sending
        if reset_data.send_email:
            # In real system, send email with new password
            pass
        
        return {
            "message": "Password reset successfully",
            "user_email": user["email"],
            "new_password": new_password,
            "email_sent": reset_data.send_email
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error resetting password: {str(e)}")

@router.post("/admin/devices/register")
async def register_iot_device(device: DeviceRegistration):
    """Register a new IoT device (Raspberry Pi)"""
    try:
        # Check if device already exists
        existing_device = next((d for d in devices_store if d["device_id"] == device.device_id), None)
        if existing_device:
            raise HTTPException(status_code=400, detail="Device ID already exists")
        
        # Verify classroom exists
        classroom = next((c for c in classes_store if c["class_code"] == device.classroom_id), None)
        if not classroom:
            raise HTTPException(status_code=404, detail="Classroom not found")
        
        new_device = {
            "device_id": device.device_id,
            "device_name": device.device_name,
            "classroom_id": device.classroom_id,
            "location": device.location,
            "api_key": device.api_key,
            "status": device.status,
            "last_seen": None,
            "registered_at": datetime.utcnow().isoformat(),
            "health_score": 100
        }
        
        devices_store.append(new_device)
        
        return {
            "message": "IoT device registered successfully",
            "device": new_device
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error registering device: {str(e)}")

@router.get("/admin/classrooms/overview")
async def get_classrooms_overview():
    """Get overview of all classrooms with statistics"""
    try:
        classroom_overview = []
        
        for classroom in classes_store:
            # Get enrolled students
            enrollments = [e for e in class_enrollments_store if e["class_id"] == classroom["id"]]
            student_count = len(enrollments)
            
            # Get assigned teachers
            assignments = [a for a in teacher_assignments_store if a["class_id"] == classroom["id"]]
            teachers = []
            for assignment in assignments:
                teacher = next((u for u in users_store if u["id"] == assignment["teacher_id"]), None)
                if teacher:
                    teachers.append({
                        "id": teacher["id"],
                        "name": teacher["name"],
                        "email": teacher["email"],
                        "role": assignment.get("role", "primary")
                    })
            
            # Get IoT devices
            classroom_devices = [d for d in devices_store if d["classroom_id"] == classroom["class_code"]]
            
            # Calculate attendance stats for this classroom
            from app.attendance import attendance_store
            classroom_attendance = []
            for enrollment in enrollments:
                student_records = [r for r in attendance_store if r["user_id"] == enrollment["student_id"]]
                classroom_attendance.extend(student_records)
            
            attendance_rate = 0
            if len(classroom_attendance) > 0:
                present_count = len([r for r in classroom_attendance if r["status"] == "present"])
                attendance_rate = (present_count / len(classroom_attendance)) * 100
            
            classroom_overview.append({
                "classroom_id": classroom["class_code"],
                "class_name": classroom["class_name"],
                "department": classroom["department"],
                "student_count": student_count,
                "teacher_count": len(teachers),
                "device_count": len(classroom_devices),
                "attendance_rate": round(attendance_rate, 2),
                "capacity": classroom.get("capacity"),
                "assigned_teachers": teachers,
                "active_devices": [d["device_id"] for d in classroom_devices if d["status"] == "active"]
            })
        
        return {
            "classrooms": classroom_overview,
            "total_classrooms": len(classes_store),
            "total_students_enrolled": sum(c["student_count"] for c in classroom_overview),
            "average_attendance_rate": round(sum(c["attendance_rate"] for c in classroom_overview) / len(classroom_overview) if classroom_overview else 0, 2)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting classroom overview: {str(e)}")

@router.get("/admin/students/analytics")
async def get_students_analytics():
    """Get detailed analytics for all students"""
    try:
        from app.attendance import attendance_store
        
        student_analytics = []
        students = [u for u in users_store if u["role"] == "student"]
        
        for student in students:
            # Get student attendance records
            student_records = [r for r in attendance_store if r["user_id"] == student["id"]]
            
            # Calculate statistics
            total_classes = len(student_records)
            attended_classes = len([r for r in student_records if r["status"] == "present"])
            missed_classes = total_classes - attended_classes
            attendance_rate = (attended_classes / total_classes * 100) if total_classes > 0 else 0
            
            # Get registered devices
            student_devices = [d for d in student_devices_store if d["student_email"] == student["email"]]
            
            # Recent activity
            recent_records = sorted(student_records, key=lambda x: x["timestamp"], reverse=True)[:5]
            
            # Trends (last 7 days)
            from datetime import timedelta
            week_ago = datetime.utcnow() - timedelta(days=7)
            recent_records_week = [
                r for r in student_records 
                if datetime.fromisoformat(r["timestamp"]) >= week_ago
            ]
            weekly_rate = 0
            if len(recent_records_week) > 0:
                weekly_present = len([r for r in recent_records_week if r["status"] == "present"])
                weekly_rate = (weekly_present / len(recent_records_week)) * 100
            
            student_analytics.append({
                "student_id": student["id"],
                "name": student["name"],
                "email": student["email"],
                "roll_no": student.get("student_id", "N/A"),
                "class_name": student.get("class_name", "N/A"),
                "department": student.get("department", "N/A"),
                "total_classes": total_classes,
                "attended_classes": attended_classes,
                "missed_classes": missed_classes,
                "attendance_rate": round(attendance_rate, 2),
                "weekly_rate": round(weekly_rate, 2),
                "devices_registered": len(student_devices),
                "last_seen": recent_records[0]["timestamp"] if recent_records else None,
                "status": "low_attendance" if attendance_rate < 75 else "good",
                "recent_activity": recent_records[:3]
            })
        
        # Sort by attendance rate (lowest first for admin attention)
        student_analytics.sort(key=lambda x: x["attendance_rate"])
        
        return {
            "students": student_analytics,
            "total_students": len(students),
            "low_attendance_count": len([s for s in student_analytics if s["attendance_rate"] < 75]),
            "average_attendance_rate": round(sum(s["attendance_rate"] for s in student_analytics) / len(student_analytics) if student_analytics else 0, 2)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting student analytics: {str(e)}")

@router.get("/admin/download/template/students")
async def download_student_template():
    """Download CSV template for bulk student upload"""
    try:
        # Create CSV template
        template_data = {
            "name": ["John Doe", "Jane Smith"],
            "email": ["john.doe@example.com", "jane.smith@example.com"],
            "roll_no": ["CS2025-001", "CS2025-002"],
            "class_name": ["Computer Science Batch 2025", "Computer Science Batch 2025"],
            "department": ["CSE", "CSE"],
            "year": [2025, 2025],
            "phone": ["+1234567890", "+1234567891"],
            "mac_address": ["aa:bb:cc:dd:ee:01", "aa:bb:cc:dd:ee:02"],
            "bluetooth_id": ["John-Phone-BT001", "Jane-Phone-BT002"],
            "rfid_tag": ["12345678", "12345679"]
        }
        
        # Convert to CSV string
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=template_data.keys())
        writer.writeheader()
        
        # Write sample rows
        for i in range(len(template_data["name"])):
            row = {key: values[i] for key, values in template_data.items()}
            writer.writerow(row)
        
        csv_content = output.getvalue()
        
        return {
            "filename": "student_bulk_upload_template.csv",
            "content": csv_content,
            "instructions": [
                "Fill in student details in the provided columns",
                "name, email, roll_no, class_name, department, year are required",
                "phone, mac_address, bluetooth_id, rfid_tag are optional",
                "Save as CSV file and upload via Admin Dashboard",
                "Duplicate emails will be skipped with error message"
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating template: {str(e)}")

# Initialize demo classrooms if none exist
def init_demo_classrooms():
    """Initialize demo classrooms for testing"""  
    if not classes_store:
        demo_classes = [
            {
                "id": 1,
                "class_code": "CS-201",
                "class_name": "Computer Science Batch 2025",
                "department": "CSE", 
                "semester": "Spring",
                "year": 2025,
                "capacity": 60,
                "description": "Advanced Computer Science program",
                "created_at": datetime.utcnow().isoformat()
            },
            {
                "id": 2,
                "class_code": "IT-101", 
                "class_name": "Information Technology Fundamentals",
                "department": "IT",
                "semester": "Spring", 
                "year": 2025,
                "capacity": 40,
                "description": "Basic IT concepts and programming",
                "created_at": datetime.utcnow().isoformat()
            }
        ]
        
        classes_store.extend(demo_classes)

# Initialize when module loads
init_demo_classrooms()