from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
from app.users import users_store

router = APIRouter()

# In-memory classes store (in production, use PostgreSQL)
classes_store: List[Dict] = []
class_enrollments_store: List[Dict] = []  # student-class mappings
teacher_assignments_store: List[Dict] = []  # teacher-class mappings
_class_id = 1
_enrollment_id = 1
_assignment_id = 1

class ClassIn(BaseModel):
    class_code: str  # e.g., "CS-201", "IT-101"
    class_name: str  # e.g., "Data Structures", "Database Systems"
    department: str
    semester: str
    year: int
    room_number: Optional[str] = None
    capacity: Optional[int] = None
    schedule: Optional[str] = None  # e.g., "Mon,Wed,Fri 10:00-11:00"
    description: Optional[str] = None

class ClassOut(BaseModel):
    id: int
    class_code: str
    class_name: str
    department: str
    semester: str
    year: int
    room_number: Optional[str] = None
    capacity: Optional[int] = None
    schedule: Optional[str] = None
    description: Optional[str] = None
    created_at: str
    teacher_count: int = 0
    student_count: int = 0

class EnrollmentIn(BaseModel):
    student_id: int
    class_id: int

class TeacherAssignmentIn(BaseModel):
    teacher_id: int
    class_id: int
    role: str = "primary"  # "primary", "assistant"

class ClassDetailsOut(BaseModel):
    class_info: ClassOut
    enrolled_students: List[Dict]
    assigned_teachers: List[Dict]
    attendance_summary: Dict

@router.post("/classes", response_model=ClassOut)
def create_class(class_data: ClassIn):
    """Create a new class"""
    global _class_id
    
    # Check if class code already exists
    if any(c["class_code"].lower() == class_data.class_code.lower() for c in classes_store):
        raise HTTPException(status_code=400, detail="Class code already exists")
    
    new_class = {
        "id": _class_id,
        "class_code": class_data.class_code,
        "class_name": class_data.class_name,
        "department": class_data.department,
        "semester": class_data.semester,
        "year": class_data.year,
        "room_number": class_data.room_number,
        "capacity": class_data.capacity,
        "schedule": class_data.schedule,
        "description": class_data.description,
        "created_at": datetime.utcnow().isoformat()
    }
    
    classes_store.append(new_class)
    _class_id += 1
    
    return ClassOut(**new_class, teacher_count=0, student_count=0)

@router.get("/classes", response_model=List[ClassOut])
def get_all_classes():
    """Get all classes with counts"""
    result = []
    
    for class_info in classes_store:
        # Count enrolled students
        student_count = len([
            e for e in class_enrollments_store 
            if e["class_id"] == class_info["id"]
        ])
        
        # Count assigned teachers
        teacher_count = len([
            a for a in teacher_assignments_store 
            if a["class_id"] == class_info["id"]
        ])
        
        result.append(ClassOut(
            **class_info,
            teacher_count=teacher_count,
            student_count=student_count
        ))
    
    return result

@router.get("/classes/{class_id}", response_model=ClassDetailsOut)
def get_class_details(class_id: int):
    """Get detailed class information"""
    class_info = next((c for c in classes_store if c["id"] == class_id), None)
    if not class_info:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Get enrolled students
    enrollments = [e for e in class_enrollments_store if e["class_id"] == class_id]
    enrolled_students = []
    
    for enrollment in enrollments:
        student = next((u for u in users_store if u["id"] == enrollment["student_id"]), None)
        if student:
            enrolled_students.append({
                "enrollment_id": enrollment["id"],
                "student_id": student["id"],
                "student_name": student["name"],
                "student_email": student["email"],
                "enrolled_at": enrollment["enrolled_at"]
            })
    
    # Get assigned teachers
    assignments = [a for a in teacher_assignments_store if a["class_id"] == class_id]
    assigned_teachers = []
    
    for assignment in assignments:
        teacher = next((u for u in users_store if u["id"] == assignment["teacher_id"]), None)
        if teacher:
            assigned_teachers.append({
                "assignment_id": assignment["id"],
                "teacher_id": teacher["id"],
                "teacher_name": teacher["name"],
                "teacher_email": teacher["email"],
                "role": assignment["role"],
                "assigned_at": assignment["assigned_at"]
            })
    
    # Calculate attendance summary (placeholder)
    attendance_summary = {
        "total_sessions": 20,  # Mock data
        "average_attendance": 85.5,
        "last_session_date": "2024-01-15",
        "attendance_trend": "stable"
    }
    
    return ClassDetailsOut(
        class_info=ClassOut(**class_info, teacher_count=len(assigned_teachers), student_count=len(enrolled_students)),
        enrolled_students=enrolled_students,
        assigned_teachers=assigned_teachers,
        attendance_summary=attendance_summary
    )

@router.post("/classes/{class_id}/enroll")
def enroll_student(class_id: int, enrollment: EnrollmentIn):
    """Enroll a student in a class"""
    global _enrollment_id
    
    # Verify class exists
    class_info = next((c for c in classes_store if c["id"] == class_id), None)
    if not class_info:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Verify student exists and is a student
    student = next((u for u in users_store if u["id"] == enrollment.student_id and u["role"] == "student"), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Check if already enrolled
    existing = next((e for e in class_enrollments_store 
                    if e["class_id"] == class_id and e["student_id"] == enrollment.student_id), None)
    if existing:
        raise HTTPException(status_code=400, detail="Student already enrolled in this class")
    
    # Create enrollment
    new_enrollment = {
        "id": _enrollment_id,
        "student_id": enrollment.student_id,
        "class_id": class_id,
        "enrolled_at": datetime.utcnow().isoformat()
    }
    
    class_enrollments_store.append(new_enrollment)
    _enrollment_id += 1
    
    return {
        "message": "Student enrolled successfully",
        "enrollment": new_enrollment,
        "student_name": student["name"],
        "class_code": class_info["class_code"]
    }

@router.post("/classes/{class_id}/assign-teacher")
def assign_teacher(class_id: int, assignment: TeacherAssignmentIn):
    """Assign a teacher to a class"""
    global _assignment_id
    
    # Verify class exists
    class_info = next((c for c in classes_store if c["id"] == class_id), None)
    if not class_info:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Verify teacher exists and is a teacher
    teacher = next((u for u in users_store if u["id"] == assignment.teacher_id and u["role"] == "teacher"), None)
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    # Check if already assigned
    existing = next((a for a in teacher_assignments_store 
                    if a["class_id"] == class_id and a["teacher_id"] == assignment.teacher_id), None)
    if existing:
        raise HTTPException(status_code=400, detail="Teacher already assigned to this class")
    
    # Create assignment
    new_assignment = {
        "id": _assignment_id,
        "teacher_id": assignment.teacher_id,
        "class_id": class_id,
        "role": assignment.role,
        "assigned_at": datetime.utcnow().isoformat()
    }
    
    teacher_assignments_store.append(new_assignment)
    _assignment_id += 1
    
    return {
        "message": "Teacher assigned successfully",
        "assignment": new_assignment,
        "teacher_name": teacher["name"],
        "class_code": class_info["class_code"]
    }

@router.delete("/classes/{class_id}/enrollments/{enrollment_id}")
def remove_student_enrollment(class_id: int, enrollment_id: int):
    """Remove a student from a class"""
    global class_enrollments_store
    
    enrollment = next((e for e in class_enrollments_store 
                      if e["id"] == enrollment_id and e["class_id"] == class_id), None)
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    
    # Remove enrollment
    class_enrollments_store = [e for e in class_enrollments_store if e["id"] != enrollment_id]
    
    return {"message": "Student removed from class successfully"}

@router.delete("/classes/{class_id}/assignments/{assignment_id}")
def remove_teacher_assignment(class_id: int, assignment_id: int):
    """Remove a teacher assignment from a class"""
    global teacher_assignments_store
    
    assignment = next((a for a in teacher_assignments_store 
                      if a["id"] == assignment_id and a["class_id"] == class_id), None)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    # Remove assignment
    teacher_assignments_store = [a for a in teacher_assignments_store if a["id"] != assignment_id]
    
    return {"message": "Teacher assignment removed successfully"}

@router.put("/classes/{class_id}")
def update_class(class_id: int, class_data: ClassIn):
    """Update class information"""
    class_info = next((c for c in classes_store if c["id"] == class_id), None)
    if not class_info:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Update class info
    class_info.update({
        "class_code": class_data.class_code,
        "class_name": class_data.class_name,
        "department": class_data.department,
        "semester": class_data.semester,
        "year": class_data.year,
        "room_number": class_data.room_number,
        "capacity": class_data.capacity,
        "schedule": class_data.schedule,
        "description": class_data.description,
        "updated_at": datetime.utcnow().isoformat()
    })
    
    return {"message": "Class updated successfully", "class": class_info}

@router.delete("/classes/{class_id}")
def delete_class(class_id: int):
    """Delete a class and all its enrollments/assignments"""
    global classes_store, class_enrollments_store, teacher_assignments_store
    
    class_info = next((c for c in classes_store if c["id"] == class_id), None)
    if not class_info:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Remove class
    classes_store = [c for c in classes_store if c["id"] != class_id]
    
    # Remove all enrollments
    class_enrollments_store = [e for e in class_enrollments_store if e["class_id"] != class_id]
    
    # Remove all teacher assignments
    teacher_assignments_store = [a for a in teacher_assignments_store if a["class_id"] != class_id]
    
    return {"message": "Class deleted successfully", "class_code": class_info["class_code"]}

# Initialize with demo classes
def init_demo_classes():
    """Initialize with demo class data"""
    global _class_id, _enrollment_id, _assignment_id
    
    if not classes_store:
        demo_classes = [
            {
                "id": _class_id,
                "class_code": "CS-101",
                "class_name": "Computer Science Fundamentals",
                "department": "Computer Science",
                "semester": "Fall",
                "year": 2024,
                "room_number": "CS-LAB-1",
                "capacity": 50,
                "schedule": "Mon,Wed,Fri 10:00-11:00",
                "description": "Introduction to computer science concepts",
                "created_at": datetime.utcnow().isoformat()
            },
            {
                "id": _class_id + 1,
                "class_code": "CS-201",
                "class_name": "Data Structures",
                "department": "Computer Science",
                "semester": "Fall",
                "year": 2024,
                "room_number": "CS-LAB-2",
                "capacity": 45,
                "schedule": "Tue,Thu 2:00-3:30",
                "description": "Advanced data structures and algorithms",
                "created_at": datetime.utcnow().isoformat()
            },
            {
                "id": _class_id + 2,
                "class_code": "CS-301",
                "class_name": "Database Systems",
                "department": "Computer Science",
                "semester": "Fall",
                "year": 2024,
                "room_number": "CS-LAB-3",
                "capacity": 40,
                "schedule": "Mon,Wed,Fri 2:00-3:00",
                "description": "Database design and management",
                "created_at": datetime.utcnow().isoformat()
            }
        ]
        
        classes_store.extend(demo_classes)
        _class_id += len(demo_classes)
        
        # Create demo enrollments and assignments
        students = [u for u in users_store if u["role"] == "student"]
        teachers = [u for u in users_store if u["role"] == "teacher"]
        
        # Enroll students in classes
        for i, student in enumerate(students[:4]):  # First 4 students
            for j, class_info in enumerate(demo_classes):
                if i <= j:  # Vary enrollment patterns
                    class_enrollments_store.append({
                        "id": _enrollment_id,
                        "student_id": student["id"],
                        "class_id": class_info["id"],
                        "enrolled_at": datetime.utcnow().isoformat()
                    })
                    _enrollment_id += 1
        
        # Assign teachers to classes
        if teachers:
            for i, class_info in enumerate(demo_classes):
                teacher_assignments_store.append({
                    "id": _assignment_id,
                    "teacher_id": teachers[0]["id"],  # Assign first teacher to all classes
                    "class_id": class_info["id"],
                    "role": "primary",
                    "assigned_at": datetime.utcnow().isoformat()
                })
                _assignment_id += 1

# Initialize demo data
init_demo_classes()