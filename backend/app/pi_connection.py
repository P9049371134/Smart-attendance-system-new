from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import Dict, Optional
import subprocess
import json
import os
import requests
from datetime import datetime
import socket

router = APIRouter()

# Pi connection store (in production, use proper database)
# Changed to use a file-based store for persistence across restarts
PI_CONNECTIONS_FILE = "pi_connections.json"

def load_pi_connections():
    """Load Pi connections from file"""
    try:
        if os.path.exists(PI_CONNECTIONS_FILE):
            with open(PI_CONNECTIONS_FILE, 'r') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading Pi connections: {e}")
    return {}

def save_pi_connections(connections):
    """Save Pi connections to file"""
    try:
        with open(PI_CONNECTIONS_FILE, 'w') as f:
            json.dump(connections, f, indent=2)
    except Exception as e:
        print(f"Error saving Pi connections: {e}")

# Load existing connections
pi_connections_store = load_pi_connections()

class PiConnectionRequest(BaseModel):
    device_id: str
    pi_ip: str
    pi_username: str = "pruthviraj"  # Default username
    tailscale_ip: Optional[str] = None

class PiConnectionResponse(BaseModel):
    device_id: str
    status: str
    message: str
    timestamp: str
    pi_ip: str
    pi_username: str

class PiVerificationResponse(BaseModel):
    device_id: str
    status: str
    message: str
    timestamp: str
    pi_ip: str
    pi_info: Optional[Dict] = None

def verify_admin_role(authorization: Optional[str] = Header(None)):
    """Verify that the user has admin role"""
    # This is a simplified version - in production, use proper authentication
    if not authorization:
        raise HTTPException(status_code=401, detail="No authorization header provided")
    
    # For demo purposes, we'll allow the connection
    return {"id": 1, "name": "Admin", "email": "admin@example.com", "role": "admin"}

def verify_pi_connection(pi_ip: str, timeout: int = 5) -> Dict:
    """
    Verify that the Raspberry Pi is actually reachable and responding
    """
    try:
        # Method 1: Ping the Pi to check if it's online
        ping_cmd = ["ping", "-c", "1", "-W", str(timeout), pi_ip]
        ping_result = subprocess.run(ping_cmd, capture_output=True, text=True, timeout=timeout+2)
        
        if ping_result.returncode != 0:
            return {
                "reachable": False,
                "message": f"Pi at {pi_ip} is not reachable via ping",
                "details": ping_result.stderr
            }
        
        # Method 2: Try to connect to a common port (SSH port 22)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((pi_ip, 22))
        sock.close()
        
        if result != 0:
            return {
                "reachable": False,
                "message": f"Pi at {pi_ip} is not responding on SSH port",
                "details": f"Connection result: {result}"
            }
        
        # Method 3: Try to get basic system info (simulated)
        # In a real implementation, you would make an API call to the Pi
        pi_info = {
            "hostname": "raspberrypi",
            "os": "Raspberry Pi OS",
            "architecture": "armv7l",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return {
            "reachable": True,
            "message": f"Pi at {pi_ip} is successfully verified",
            "pi_info": pi_info
        }
        
    except subprocess.TimeoutExpired:
        return {
            "reachable": False,
            "message": f"Timeout while trying to reach Pi at {pi_ip}",
            "details": "Ping command timed out"
        }
    except Exception as e:
        return {
            "reachable": False,
            "message": f"Error verifying Pi at {pi_ip}: {str(e)}",
            "details": str(e)
        }

@router.post("/pi/connect", response_model=PiConnectionResponse)
def connect_pi_to_device(request: PiConnectionRequest, admin_user = Depends(verify_admin_role)):
    """Connect Raspberry Pi to a device (Admin only)"""
    try:
        # First, verify that the Pi is actually reachable
        verification = verify_pi_connection(request.pi_ip)
        
        if not verification["reachable"]:
            raise HTTPException(status_code=400, detail=verification["message"])
        
        # Store connection info
        connection_info = {
            "device_id": request.device_id,
            "pi_ip": request.pi_ip,
            "pi_username": request.pi_username,
            "tailscale_ip": request.tailscale_ip,
            "connected_at": datetime.utcnow().isoformat(),
            "status": "connected",
            "verified": True,
            "pi_info": verification.get("pi_info", {})
        }
        
        pi_connections_store[request.device_id] = connection_info
        save_pi_connections(pi_connections_store)  # Save to file for persistence
        
        return PiConnectionResponse(
            device_id=request.device_id,
            status="success",
            message=f"Pi successfully connected and verified for device {request.device_id}",
            timestamp=datetime.utcnow().isoformat(),
            pi_ip=request.pi_ip,
            pi_username=request.pi_username
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to connect Pi: {str(e)}")

@router.get("/pi/status/{device_id}", response_model=PiVerificationResponse)
def get_pi_status(device_id: str, admin_user = Depends(verify_admin_role)):
    """Get Pi connection status for a device (Admin only)"""
    if device_id not in pi_connections_store:
        raise HTTPException(status_code=404, detail="No Pi connection found for this device")
    
    connection = pi_connections_store[device_id]
    
    # Re-verify the connection to ensure it's still active
    verification = verify_pi_connection(connection["pi_ip"])
    
    # Update the connection status
    connection["verified"] = verification["reachable"]
    if not verification["reachable"]:
        connection["status"] = "disconnected"
    
    pi_connections_store[device_id] = connection
    
    return PiVerificationResponse(
        device_id=connection["device_id"],
        status=connection["status"],
        message=f"Pi connection status for device {device_id}: {'Verified' if verification['reachable'] else 'Not reachable'}",
        timestamp=connection.get("connected_at", datetime.utcnow().isoformat()),
        pi_ip=connection["pi_ip"],
        pi_info=verification.get("pi_info", None)
    )

@router.post("/pi/disconnect/{device_id}")
def disconnect_pi(device_id: str, admin_user = Depends(verify_admin_role)):
    """Disconnect Pi from a device (Admin only)"""
    if device_id in pi_connections_store:
        del pi_connections_store[device_id]
        save_pi_connections(pi_connections_store)  # Save to file for persistence
        return {"message": f"Pi disconnected from device {device_id}", "device_id": device_id}
    else:
        raise HTTPException(status_code=404, detail="No Pi connection found for this device")

@router.post("/pi/verify/{device_id}", response_model=PiVerificationResponse)
def verify_pi_connection_endpoint(device_id: str, admin_user = Depends(verify_admin_role)):
    """Manually verify Pi connection for a device (Admin only)"""
    if device_id not in pi_connections_store:
        raise HTTPException(status_code=404, detail="No Pi connection found for this device")
    
    connection = pi_connections_store[device_id]
    verification = verify_pi_connection(connection["pi_ip"])
    
    # Update the connection status
    connection["verified"] = verification["reachable"]
    connection["last_verified"] = datetime.utcnow().isoformat()
    
    if not verification["reachable"]:
        connection["status"] = "disconnected"
    else:
        connection["status"] = "connected"
    
    pi_connections_store[device_id] = connection
    save_pi_connections(pi_connections_store)  # Save to file for persistence
    
    return PiVerificationResponse(
        device_id=connection["device_id"],
        status=connection["status"],
        message=verification["message"],
        timestamp=connection.get("last_verified", datetime.utcnow().isoformat()),
        pi_ip=connection["pi_ip"],
        pi_info=verification.get("pi_info", None)
    )

# Initialize with demo connection for Himanshu's Pi
def init_demo_pi_connection():
    """Initialize with demo Pi connection for testing"""
    if not pi_connections_store:  # Only add if empty
        # This would be populated with actual Pi connection data
        pass

# Initialize demo data when module loads
init_demo_pi_connection()