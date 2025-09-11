from fastapi import APIRouter, HTTPException, Depends, Header
from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import secrets
import string
from app.users import users_store

router = APIRouter()

# In-memory IoT devices store (in production, use proper database)
devices_store: List[Dict] = []
_device_id = 1

class DeviceIn(BaseModel):
    device_name: str
    classroom_id: str
    classroom_name: str
    location: str
    description: Optional[str] = None

class DeviceOut(BaseModel):
    id: int
    device_id: str
    device_name: str
    classroom_id: str
    classroom_name: str
    location: str
    description: Optional[str] = None
    api_key: str
    status: str
    created_at: str
    last_seen: Optional[str] = None

class DeviceUpdate(BaseModel):
    device_name: Optional[str] = None
    classroom_name: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None

def generate_api_key() -> str:
    """Generate a secure API key for IoT devices"""
    return ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(32))

def generate_device_id() -> str:
    """Generate a unique device ID"""
    return f"PI_{datetime.now().strftime('%Y%m%d')}_{secrets.token_hex(4).upper()}"

def verify_admin_role(authorization: Optional[str] = Header(None)):
    """Verify that the user has admin role"""
    if not authorization:
        raise HTTPException(status_code=401, detail="No authorization header provided")
    
    try:
        import firebase_admin
        
        # Check if Firebase is initialized
        if not firebase_admin._apps:
            # Firebase not initialized - use fallback authentication
            return verify_admin_fallback(authorization)
        
        # Use Firebase authentication (preferred method)
        try:
            from app.auth import get_current_user_info
            user_info = get_current_user_info(authorization)
            user_data = user_info.get("user_data")
            
            if not user_data or user_data.get("role") != "admin":
                raise HTTPException(status_code=403, detail="Admin access required")
            
            return user_data
        except Exception as firebase_error:
            # If Firebase auth fails specifically, try fallback for compatibility
            print(f"Firebase auth failed, trying fallback: {firebase_error}")
            return verify_admin_fallback(authorization)
        
    except Exception as e:
        # If Firebase auth fails, try fallback
        if "Firebase not initialized" in str(e) or "500" in str(e):
            return verify_admin_fallback(authorization)
        raise HTTPException(status_code=401, detail=f"Authentication failed: {str(e)}")

def verify_admin_fallback(authorization: str):
    """Fallback admin verification when Firebase service account is not available"""
    try:
        # Extract token
        token = authorization.replace("Bearer ", "") if authorization.startswith("Bearer ") else authorization
        
        # For development: Allow specific Firebase tokens from your email
        # This is a simplified check - in production you'd validate the JWT properly
        
        # Try to decode the JWT token to get email (even without verification)
        import jwt
        try:
            # Decode without verification (only for development)
            decoded = jwt.decode(token, options={"verify_signature": False})
            email = decoded.get("email")
            
            # Check if it's your admin email
            if email == "pruthvirajpedgaonkar039@gmail.com":
                return {
                    "id": 1,
                    "name": "Pruthviraj Pedgaonkar",
                    "email": email,
                    "role": "admin"
                }
            
            # Check against backend users store
            from app.users import users_store
            user_data = next((u for u in users_store if u["email"] == email and u["role"] == "admin"), None)
            
            if user_data:
                return user_data
                
        except:
            pass
        
        # If JWT decode fails, reject
        raise HTTPException(status_code=403, detail="Admin access required")
        
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")

@router.post("/devices", response_model=DeviceOut)
def create_device(device: DeviceIn, admin_user = Depends(verify_admin_role)):
    """Create a new IoT device (Admin only)"""
    global _device_id
    
    # Check if classroom_id already has a device
    existing_device = next((d for d in devices_store if d["classroom_id"] == device.classroom_id), None)
    if existing_device:
        raise HTTPException(status_code=400, detail=f"Device already exists for classroom {device.classroom_id}")
    
    new_device = {
        "id": _device_id,
        "device_id": generate_device_id(),
        "device_name": device.device_name,
        "classroom_id": device.classroom_id,
        "classroom_name": device.classroom_name,
        "location": device.location,
        "description": device.description,
        "api_key": generate_api_key(),
        "status": "active",
        "created_at": datetime.utcnow().isoformat(),
        "last_seen": None
    }
    
    devices_store.append(new_device)
    _device_id += 1
    
    return DeviceOut(**new_device)

@router.get("/devices", response_model=List[DeviceOut])
def get_devices(admin_user = Depends(verify_admin_role)):
    """Get all IoT devices (Admin only)"""
    return [DeviceOut(**device) for device in devices_store]

@router.get("/devices/{device_id}", response_model=DeviceOut)
def get_device(device_id: str, admin_user = Depends(verify_admin_role)):
    """Get device by device_id (Admin only)"""
    device = next((d for d in devices_store if d["device_id"] == device_id), None)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return DeviceOut(**device)

@router.put("/devices/{device_id}", response_model=DeviceOut)
def update_device(device_id: str, device_update: DeviceUpdate, admin_user = Depends(verify_admin_role)):
    """Update device information (Admin only)"""
    device = next((d for d in devices_store if d["device_id"] == device_id), None)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Update only provided fields
    update_data = device_update.dict(exclude_unset=True)
    device.update(update_data)
    
    return DeviceOut(**device)

@router.post("/devices/{device_id}/rotate-key")
def rotate_api_key(device_id: str, admin_user = Depends(verify_admin_role)):
    """Rotate API key for a device (Admin only)"""
    device = next((d for d in devices_store if d["device_id"] == device_id), None)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    old_key = device["api_key"]
    device["api_key"] = generate_api_key()
    
    return {
        "message": "API key rotated successfully",
        "device_id": device_id,
        "old_key": old_key[:8] + "...",  # Show only first 8 chars for security
        "new_key": device["api_key"]
    }

@router.delete("/devices/{device_id}")
def delete_device(device_id: str, admin_user = Depends(verify_admin_role)):
    """Delete a device (Admin only)"""
    global devices_store
    device = next((d for d in devices_store if d["device_id"] == device_id), None)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    devices_store = [d for d in devices_store if d["device_id"] != device_id]
    return {"message": "Device deleted successfully", "device_id": device_id}

def verify_device_api_key(device_id: str, api_key: str) -> Dict:
    """Verify device ID and API key combination"""
    device = next((d for d in devices_store if d["device_id"] == device_id), None)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    if device["api_key"] != api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    if device["status"] != "active":
        raise HTTPException(status_code=403, detail="Device is not active")
    
    # Update last seen timestamp
    device["last_seen"] = datetime.utcnow().isoformat()
    
    return device

# Initialize with demo device for testing
def init_demo_devices():
    """Initialize with demo IoT devices for testing"""
    global _device_id, devices_store
    
    if not devices_store:  # Only add if empty
        demo_devices = [
            {
                "device_name": "Himanshu's Main Pi",
                "classroom_id": "ROOM_A_101",
                "classroom_name": "Computer Science Lab A",
                "location": "Building A, Floor 1, Room 101", 
                "description": "Himanshu Dandekar's Raspberry Pi 4 with RFID support - Main classroom scanner"
            },
            {
                "device_name": "Classroom B - Pi Device", 
                "classroom_id": "ROOM_B_202",
                "classroom_name": "Mathematics Classroom B",
                "location": "Building B, Floor 2, Room 202",
                "description": "IoT device for Math classroom"
            }
        ]
        
        for device_data in demo_devices:
            device = {
                "id": _device_id,
                "device_id": generate_device_id(),
                **device_data,
                "api_key": generate_api_key(),
                "status": "active",
                "created_at": datetime.utcnow().isoformat(),
                "last_seen": None
            }
            devices_store.append(device)
            _device_id += 1

# Initialize demo data when module loads
init_demo_devices()