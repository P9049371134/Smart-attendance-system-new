from fastapi import APIRouter, HTTPException, Request, Header
from pydantic import BaseModel
from typing import Optional
import firebase_admin # type: ignore
from firebase_admin import credentials, auth # type: ignore
import os

router = APIRouter()

# Initialize Firebase once
if not firebase_admin._apps:
    # Try to load service account key
    service_account_path = "firebase-service-account.json"
    if os.path.exists(service_account_path):
        cred = credentials.Certificate(service_account_path)
        firebase_admin.initialize_app(cred)
    else:
        print("⚠️ Warning: Firebase service account file not found. Some auth features may not work.")
        print("Please add your firebase-service-account.json file to the backend directory.")

class TokenVerificationRequest(BaseModel):
    token: str

@router.post("/verify-token")
def verify_token_post(request: TokenVerificationRequest):
    """Verify Firebase ID token (POST version)"""
    try:
        if not firebase_admin._apps:
            raise HTTPException(status_code=500, detail="Firebase not initialized")
            
        decoded = auth.verify_id_token(request.token)
        return {
            "valid": True,
            "uid": decoded["uid"], 
            "email": decoded.get("email"),
            "name": decoded.get("name"),
            "email_verified": decoded.get("email_verified", False)
        }
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")

@router.get("/verify-token")
def verify_token_get(authorization: Optional[str] = Header(None)):
    """Verify Firebase ID token (GET version with header)"""
    if not authorization:
        raise HTTPException(status_code=401, detail="No authorization header provided")
    
    try:
        if not firebase_admin._apps:
            raise HTTPException(status_code=500, detail="Firebase not initialized")
            
        # Remove 'Bearer ' prefix if present
        token = authorization.replace("Bearer ", "") if authorization.startswith("Bearer ") else authorization
        decoded = auth.verify_id_token(token)
        return {
            "valid": True,
            "uid": decoded["uid"], 
            "email": decoded.get("email"),
            "name": decoded.get("name"),
            "email_verified": decoded.get("email_verified", False)
        }
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")

@router.get("/me")
def get_current_user_info(authorization: Optional[str] = Header(None)):
    """Get current user information from token"""
    if not authorization:
        raise HTTPException(status_code=401, detail="No authorization header provided")
    
    try:
        if not firebase_admin._apps:
            raise HTTPException(status_code=500, detail="Firebase not initialized")
            
        token = authorization.replace("Bearer ", "") if authorization.startswith("Bearer ") else authorization
        decoded = auth.verify_id_token(token)
        
        # You could also fetch additional user data from your users store here
        from app.users import users_store
        user_data = next((u for u in users_store if u["email"] == decoded.get("email")), None)
        
        return {
            "firebase_uid": decoded["uid"],
            "email": decoded.get("email"),
            "name": decoded.get("name"),
            "email_verified": decoded.get("email_verified", False),
            "user_data": user_data  # Additional user data from your system
        }
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")

class UpdatePasswordRequest(BaseModel):
    email: str
    new_password: str

@router.post("/update-password")
def update_user_password(request: UpdatePasswordRequest):
    """Update Firebase user password (admin only)"""
    try:
        if not firebase_admin._apps:
            raise HTTPException(status_code=500, detail="Firebase not initialized")
        
        # Find the user by email
        user = auth.get_user_by_email(request.email)
        
        # Update the user's password
        auth.update_user(user.uid, password=request.new_password)
        
        return {"message": f"Password updated successfully for {request.email}"}
    except firebase_admin.auth.UserNotFoundError:
        # If user doesn't exist, create them
        try:
            user = auth.create_user(
                email=request.email,
                password=request.new_password
            )
            return {"message": f"User created and password set for {request.email}"}
        except Exception as create_error:
            raise HTTPException(status_code=500, detail=f"Failed to create user: {str(create_error)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update password: {str(e)}")
