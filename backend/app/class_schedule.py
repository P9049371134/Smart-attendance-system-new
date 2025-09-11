from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime, time, timedelta
import json

router = APIRouter()

# In-memory class schedule store
class_schedules_store: List[Dict] = []
_schedule_id = 1

class ClassScheduleIn(BaseModel):
    class_id: int
    class_code: str
    day_of_week: str  # "monday", "tuesday", etc.
    start_time: str   # "10:00"
    end_time: str     # "11:30"
    duration_minutes: int
    classroom_id: str
    teacher_id: Optional[int] = None
    is_active: bool = True

class ClassScheduleOut(BaseModel):
    id: int
    class_id: int
    class_code: str
    day_of_week: str
    start_time: str
    end_time: str
    duration_minutes: int
    classroom_id: str
    teacher_id: Optional[int] = None
    is_active: bool
    created_at: str

class ClassSessionStatus(BaseModel):
    is_class_time: bool
    class_code: str
    status: str  # "active", "not_started", "ended", "no_class"
    start_time: str
    end_time: str
    minutes_elapsed: int
    minutes_remaining: int
    late_threshold_minutes: int
    is_late_entry: bool

def parse_time_string(time_str: str) -> time:
    """Parse time string in HH:MM format"""
    try:
        hour, minute = map(int, time_str.split(':'))
        return time(hour, minute)
    except:
        raise ValueError(f"Invalid time format: {time_str}")

def get_current_day_name() -> str:
    """Get current day name in lowercase"""
    return datetime.now().strftime('%A').lower()

def is_time_in_range(current_time: time, start_time: time, end_time: time, grace_minutes: int = 5) -> Dict:
    """Check if current time is within class schedule with grace period"""
    # Convert times to minutes for easier calculation
    current_minutes = current_time.hour * 60 + current_time.minute
    start_minutes = start_time.hour * 60 + start_time.minute
    end_minutes = end_time.hour * 60 + end_time.minute
    
    # Add grace period before class starts
    start_with_grace = start_minutes - grace_minutes
    
    # Class status logic
    if current_minutes < start_with_grace:
        status = "not_started"
        minutes_until_start = start_minutes - current_minutes
        return {
            "is_active": False,
            "status": status,
            "minutes_elapsed": 0,
            "minutes_remaining": end_minutes - start_minutes,
            "minutes_until_start": minutes_until_start,
            "is_late": False
        }
    elif start_with_grace <= current_minutes <= end_minutes:
        status = "active"
        minutes_elapsed = max(0, current_minutes - start_minutes)
        minutes_remaining = max(0, end_minutes - current_minutes)
        is_late = current_minutes > start_minutes + 10  # 10 min late threshold
        
        return {
            "is_active": True,
            "status": status,
            "minutes_elapsed": minutes_elapsed,
            "minutes_remaining": minutes_remaining,
            "minutes_until_start": 0,
            "is_late": is_late
        }
    else:
        status = "ended"
        return {
            "is_active": False,
            "status": status,
            "minutes_elapsed": end_minutes - start_minutes,
            "minutes_remaining": 0,
            "minutes_until_start": 0,
            "is_late": False
        }

@router.post("/class-schedules", response_model=ClassScheduleOut)
def create_class_schedule(schedule: ClassScheduleIn):
    """Create a new class schedule"""
    global _schedule_id
    
    # Validate time format
    try:
        parse_time_string(schedule.start_time)
        parse_time_string(schedule.end_time)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    new_schedule = {
        "id": _schedule_id,
        "class_id": schedule.class_id,
        "class_code": schedule.class_code,
        "day_of_week": schedule.day_of_week.lower(),
        "start_time": schedule.start_time,
        "end_time": schedule.end_time,
        "duration_minutes": schedule.duration_minutes,
        "classroom_id": schedule.classroom_id,
        "teacher_id": schedule.teacher_id,
        "is_active": schedule.is_active,
        "created_at": datetime.utcnow().isoformat()
    }
    
    class_schedules_store.append(new_schedule)
    _schedule_id += 1
    
    return ClassScheduleOut(**new_schedule)

@router.get("/class-schedules", response_model=List[ClassScheduleOut])
def get_all_class_schedules():
    """Get all class schedules"""
    return [ClassScheduleOut(**schedule) for schedule in class_schedules_store]

@router.get("/class-schedules/classroom/{classroom_id}")
def get_classroom_schedule(classroom_id: str):
    """Get current and upcoming classes for a specific classroom"""
    current_day = get_current_day_name()
    current_time = datetime.now().time()
    
    classroom_schedules = [
        s for s in class_schedules_store 
        if s["classroom_id"] == classroom_id and s["is_active"]
    ]
    
    if not classroom_schedules:
        return {
            "classroom_id": classroom_id,
            "current_day": current_day,
            "current_time": current_time.strftime("%H:%M"),
            "status": "no_classes_scheduled",
            "message": "No classes scheduled for this classroom"
        }
    
    # Find today's classes
    today_classes = [
        s for s in classroom_schedules 
        if s["day_of_week"] == current_day
    ]
    
    if not today_classes:
        return {
            "classroom_id": classroom_id,
            "current_day": current_day,
            "current_time": current_time.strftime("%H:%M"),
            "status": "no_classes_today",
            "message": "No classes scheduled for today",
            "total_weekly_classes": len(classroom_schedules)
        }
    
    # Check each class for current status
    current_class = None
    upcoming_classes = []
    
    for class_schedule in today_classes:
        start_time = parse_time_string(class_schedule["start_time"])
        end_time = parse_time_string(class_schedule["end_time"])
        
        time_status = is_time_in_range(current_time, start_time, end_time)
        
        class_info = {
            **class_schedule,
            **time_status
        }
        
        if time_status["is_active"]:
            current_class = class_info
        elif time_status["status"] == "not_started":
            upcoming_classes.append(class_info)
    
    return {
        "classroom_id": classroom_id,
        "current_day": current_day,
        "current_time": current_time.strftime("%H:%M"),
        "current_class": current_class,
        "upcoming_classes": sorted(upcoming_classes, key=lambda x: x["start_time"]),
        "total_today_classes": len(today_classes),
        "total_weekly_classes": len(classroom_schedules)
    }

@router.get("/class-schedules/validate-attendance/{classroom_id}")
def validate_class_time_for_attendance(classroom_id: str):
    """
    Validate if it's appropriate time to mark attendance in a classroom
    This is called by IoT devices before processing attendance
    """
    current_day = get_current_day_name()
    current_time = datetime.now().time()
    
    # Get today's schedule for this classroom
    today_schedules = [
        s for s in class_schedules_store 
        if s["classroom_id"] == classroom_id 
        and s["day_of_week"] == current_day 
        and s["is_active"]
    ]
    
    if not today_schedules:
        return {
            "is_valid_time": False,
            "reason": "no_class_scheduled",
            "message": f"No classes scheduled for {classroom_id} on {current_day}",
            "classroom_id": classroom_id,
            "current_time": current_time.strftime("%H:%M")
        }
    
    # Check if we're in any class time
    for schedule in today_schedules:
        start_time = parse_time_string(schedule["start_time"])
        end_time = parse_time_string(schedule["end_time"])
        
        time_status = is_time_in_range(current_time, start_time, end_time, grace_minutes=5)
        
        if time_status["is_active"]:
            return {
                "is_valid_time": True,
                "reason": "class_in_session",
                "class_code": schedule["class_code"],
                "class_id": schedule["class_id"],
                "start_time": schedule["start_time"],
                "end_time": schedule["end_time"],
                "minutes_elapsed": time_status["minutes_elapsed"],
                "minutes_remaining": time_status["minutes_remaining"],
                "is_late_entry": time_status["is_late"],
                "late_threshold_minutes": 10,
                "attendance_status": "late" if time_status["is_late"] else "on_time",
                "classroom_id": classroom_id,
                "current_time": current_time.strftime("%H:%M")
            }
    
    # No active class found
    next_class = None
    for schedule in today_schedules:
        start_time = parse_time_string(schedule["start_time"])
        if current_time < start_time:
            if not next_class or start_time < parse_time_string(next_class["start_time"]):
                next_class = schedule
    
    if next_class:
        start_time = parse_time_string(next_class["start_time"])
        current_minutes = current_time.hour * 60 + current_time.minute
        start_minutes = start_time.hour * 60 + start_time.minute
        minutes_until = start_minutes - current_minutes
        
        return {
            "is_valid_time": False,
            "reason": "class_not_started",
            "message": f"Next class ({next_class['class_code']}) starts in {minutes_until} minutes",
            "next_class": next_class,
            "minutes_until_next": minutes_until,
            "classroom_id": classroom_id,
            "current_time": current_time.strftime("%H:%M")
        }
    
    return {
        "is_valid_time": False,
        "reason": "classes_ended",
        "message": "All classes for today have ended",
        "classroom_id": classroom_id,
        "current_time": current_time.strftime("%H:%M")
    }

def init_demo_schedules():
    """Initialize with demo class schedules"""
    global _schedule_id, class_schedules_store
    
    if not class_schedules_store:
        demo_schedules = [
            {
                "class_id": 1,
                "class_code": "CS-101",
                "day_of_week": "monday",
                "start_time": "09:00",
                "end_time": "10:30",
                "duration_minutes": 90,
                "classroom_id": "ROOM_A_101",
                "teacher_id": 2,
                "is_active": True
            },
            {
                "class_id": 1,
                "class_code": "CS-101",
                "day_of_week": "wednesday",
                "start_time": "09:00",
                "end_time": "10:30",
                "duration_minutes": 90,
                "classroom_id": "ROOM_A_101",
                "teacher_id": 2,
                "is_active": True
            },
            {
                "class_id": 1,
                "class_code": "CS-101",
                "day_of_week": "friday",
                "start_time": "09:00",
                "end_time": "10:30",
                "duration_minutes": 90,
                "classroom_id": "ROOM_A_101",
                "teacher_id": 2,
                "is_active": True
            },
            {
                "class_id": 2,
                "class_code": "CS-201",
                "day_of_week": "tuesday",
                "start_time": "14:00",
                "end_time": "15:30",
                "duration_minutes": 90,
                "classroom_id": "ROOM_A_101",
                "teacher_id": 2,
                "is_active": True
            },
            {
                "class_id": 2,
                "class_code": "CS-201",
                "day_of_week": "thursday",
                "start_time": "14:00",
                "end_time": "15:30",
                "duration_minutes": 90,
                "classroom_id": "ROOM_A_101",
                "teacher_id": 2,
                "is_active": True
            }
        ]
        
        for schedule_data in demo_schedules:
            schedule = {
                "id": _schedule_id,
                **schedule_data,
                "created_at": datetime.utcnow().isoformat()
            }
            class_schedules_store.append(schedule)
            _schedule_id += 1

# Initialize demo data
init_demo_schedules()