from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import firebase_admin
from firebase_admin import auth

router = APIRouter()

# In-memory user store for demo (in production, use a proper database)
users_store: List[Dict] = []
_user_id = 1

class UserIn(BaseModel):
    name: str
    email: str
    role: str = "student"
    # Optional extended fields for comprehensive user creation
    roll_no: Optional[str] = None
    class_name: Optional[str] = None
    department: Optional[str] = None
    year: Optional[int] = None
    phone: Optional[str] = None
    mac_address: Optional[str] = None
    bluetooth_id: Optional[str] = None
    rfid_tag: Optional[str] = None
    parent_email: Optional[str] = None
    employee_id: Optional[str] = None
    subject: Optional[str] = None
    assigned_classrooms: Optional[List[str]] = []
    
class DetailedStudentIn(BaseModel):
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
    parent_email: Optional[str] = None
    
class DetailedTeacherIn(BaseModel):
    name: str
    email: str
    employee_id: str
    department: str
    subject: str
    phone: Optional[str] = None
    assigned_classrooms: List[str] = []  # "student" or "teacher"

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: str
    
class DetailedStudentOut(BaseModel):
    id: int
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
    parent_email: Optional[str] = None
    created_at: str
    last_login: Optional[str] = None
    
class DetailedTeacherOut(BaseModel):
    id: int
    name: str
    email: str
    employee_id: str
    department: str
    subject: str
    phone: Optional[str] = None
    assigned_classrooms: List[str] = []
    created_at: str
    last_login: Optional[str] = None
    created_at: str
    firebase_uid: Optional[str] = None

def get_current_user(token: str = None):
    """Get current user from Firebase token"""
    if not token:
        raise HTTPException(status_code=401, detail="No token provided")
    
    try:
        # Remove 'Bearer ' prefix if present
        clean_token = token.replace("Bearer ", "") if token.startswith("Bearer ") else token
        decoded = auth.verify_id_token(clean_token)
        return decoded
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")

@router.post("/users", response_model=UserOut)
def create_user(user: UserIn, firebase_token: str = None):
    """Create a new user (can be called after Firebase registration)"""
    global _user_id
    
    # Check if user already exists
    existing_user = next((u for u in users_store if u["email"] == user.email), None)
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    firebase_uid = None
    if firebase_token:
        try:
            decoded = get_current_user(firebase_token)
            firebase_uid = decoded["uid"]
        except:
            pass  # Optional Firebase integration
    
    # Handle different user types with extended fields
    new_user = {
        "id": _user_id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "created_at": datetime.utcnow().isoformat(),
        "firebase_uid": firebase_uid
    }
    
    # Add additional fields if they exist (from dict conversion)
    user_dict = user.dict() if hasattr(user, 'dict') else vars(user)
    for field in ['roll_no', 'class_name', 'department', 'year', 'phone', 
                  'mac_address', 'bluetooth_id', 'rfid_tag', 'parent_email',
                  'employee_id', 'subject', 'assigned_classrooms']:
        if field in user_dict and user_dict[field] is not None:
            new_user[field] = user_dict[field]
    
    users_store.append(new_user)
    _user_id += 1
    
    return UserOut(**{k: v for k, v in new_user.items() if k in ['id', 'name', 'email', 'role']})

@router.get("/users", response_model=List[UserOut])
def get_users():
    """Get all users"""
    return [UserOut(**user) for user in users_store]

@router.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int):
    """Get user by ID"""
    user = next((u for u in users_store if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserOut(**user)

@router.get("/users/email/{email}", response_model=UserOut)
def get_user_by_email(email: str):
    """Get user by email"""
    user = next((u for u in users_store if u["email"] == email), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserOut(**user)

@router.put("/users/{user_id}", response_model=UserOut)
def update_user(user_id: int, user: UserIn):
    """Update user by ID"""
    existing_user = next((u for u in users_store if u["id"] == user_id), None)
    if not existing_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    existing_user.update({
        "name": user.name,
        "email": user.email,
        "role": user.role
    })
    
    return UserOut(**existing_user)

@router.delete("/users/{user_id}")
def delete_user(user_id: int):
    """Delete user by ID"""
    global users_store
    user = next((u for u in users_store if u["id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    users_store = [u for u in users_store if u["id"] != user_id]
    return {"message": "User deleted successfully"}

# Initialize with some demo data
def init_demo_users():
    """Initialize with demo users for testing"""
    global _user_id, users_store
    
    if not users_store:  # Only add if empty
        demo_users = [
            {"name": "Pruthviraj Pedgaonkar", "email": "pruthvirajpedgaonkar039@gmail.com", "role": "admin"},
            {"name": "Himanshu Dandekar", "email": "dandekarhimanshu2006@gmail.com", "role": "admin"},
            {"name": "John Student", "email": "student@test.com", "role": "student"},
            {"name": "Jane Teacher", "email": "teacher@test.com", "role": "teacher"},
            {"name": "Alice Student", "email": "alice@test.com", "role": "student"},
            {"name": "Bob Student", "email": "bob@test.com", "role": "student"},
        ]
        
        for user_data in demo_users:
            user = {
                "id": _user_id,
                **user_data,
                "created_at": datetime.utcnow().isoformat(),
                "firebase_uid": None
            }
            users_store.append(user)
            _user_id += 1

# Initialize demo data when module loads
init_demo_users()