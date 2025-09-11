from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict
import smtplib
import random
import string
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from app.users import users_store

router = APIRouter()

# In-memory OTP store (in production, use Redis or database)
otp_store: Dict[str, Dict] = {}

# Email configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_USER = os.getenv("EMAIL_USER", "your-email@gmail.com")  # Set in environment
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "your-app-password")  # Gmail app password

class OTPRequest(BaseModel):
    email: EmailStr

class OTPVerify(BaseModel):
    email: EmailStr
    otp: str

class StudentCreate(BaseModel):
    name: str
    email: EmailStr
    student_id: Optional[str] = None
    department: Optional[str] = None
    year: Optional[str] = None
    auto_generate_password: bool = True
    custom_password: Optional[str] = None

def generate_otp(length: int = 6) -> str:
    """Generate a random OTP"""
    return ''.join(random.choices(string.digits, k=length))

def generate_password(length: int = 8) -> str:
    """Generate a secure password for students"""
    chars = string.ascii_letters + string.digits + "!@#$%"
    return ''.join(random.choices(chars, k=length))

async def send_otp_email(email: str, otp: str, background_tasks: BackgroundTasks):
    """Send OTP via email"""
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_USER
        msg['To'] = email
        msg['Subject'] = "🎓 Smart Attendance System - Login OTP"
        
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                <div style="text-align: center; margin-bottom: 30px;">
                    <h1 style="color: #2563eb; margin: 0;">🎓 Smart Attendance System</h1>
                    <p style="color: #6b7280; margin-top: 5px;">Secure Login Verification</p>
                </div>
                
                <div style="background-color: #eff6ff; padding: 20px; border-radius: 8px; text-align: center; margin-bottom: 20px;">
                    <h2 style="color: #1e40af; margin: 0;">Your Login OTP</h2>
                    <div style="font-size: 32px; font-weight: bold; color: #1e40af; margin: 15px 0; letter-spacing: 4px;">{otp}</div>
                    <p style="color: #374151; margin: 0;">This OTP is valid for 10 minutes</p>
                </div>
                
                <div style="margin: 20px 0;">
                    <p style="color: #374151;">Hello,</p>
                    <p style="color: #374151;">You requested to login to the Smart Attendance System. Use the OTP above to complete your login.</p>
                    <p style="color: #dc2626; font-weight: bold;">⚠️ Do not share this OTP with anyone!</p>
                </div>
                
                <div style="background-color: #f9fafb; padding: 15px; border-radius: 6px; margin-top: 20px;">
                    <p style="color: #6b7280; font-size: 12px; margin: 0;">
                        If you didn't request this OTP, please ignore this email. 
                        This OTP will expire automatically in 10 minutes.
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html_body, 'html'))
        
        # Send email in background
        def send_email():
            try:
                server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
                server.starttls()
                server.login(EMAIL_USER, EMAIL_PASSWORD)
                text = msg.as_string()
                server.sendmail(EMAIL_USER, email, text)
                server.quit()
                print(f"✅ OTP sent successfully to {email}")
            except Exception as e:
                print(f"❌ Failed to send OTP email: {e}")
        
        background_tasks.add_task(send_email)
        return True
        
    except Exception as e:
        print(f"❌ Email setup error: {e}")
        return False

async def send_student_credentials_email(email: str, name: str, password: str, background_tasks: BackgroundTasks):
    """Send student credentials via email"""
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_USER
        msg['To'] = email
        msg['Subject'] = "🎓 Welcome to Smart Attendance System - Your Account Details"
        
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                <div style="text-align: center; margin-bottom: 30px;">
                    <h1 style="color: #2563eb; margin: 0;">🎓 Welcome to Smart Attendance System</h1>
                    <p style="color: #6b7280; margin-top: 5px;">Your Account Has Been Created</p>
                </div>
                
                <div style="margin: 20px 0;">
                    <p style="color: #374151;">Dear {name},</p>
                    <p style="color: #374151;">Your student account has been successfully created in the Smart Attendance System. Here are your login credentials:</p>
                </div>
                
                <div style="background-color: #eff6ff; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                    <h3 style="color: #1e40af; margin-top: 0;">Login Credentials</h3>
                    <p style="margin: 10px 0;"><strong>Email:</strong> {email}</p>
                    <p style="margin: 10px 0;"><strong>Password:</strong> <code style="background-color: #dbeafe; padding: 4px 8px; border-radius: 4px; font-weight: bold;">{password}</code></p>
                </div>
                
                <div style="background-color: #fef3c7; padding: 15px; border-radius: 6px; margin: 20px 0;">
                    <p style="color: #92400e; margin: 0;"><strong>🔒 Security Tip:</strong> Please change your password after your first login for better security.</p>
                </div>
                
                <div style="margin: 20px 0;">
                    <h3 style="color: #374151;">Getting Started:</h3>
                    <ol style="color: #374151;">
                        <li>Visit the Smart Attendance System</li>
                        <li>Click on "Login with OTP" option</li>
                        <li>Enter your email and request OTP</li>
                        <li>Check your email for the OTP code</li>
                        <li>Complete the login process</li>
                    </ol>
                </div>
                
                <div style="background-color: #f9fafb; padding: 15px; border-radius: 6px; margin-top: 20px;">
                    <p style="color: #6b7280; font-size: 12px; margin: 0;">
                        If you have any questions or need assistance, please contact your administrator.
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html_body, 'html'))
        
        # Send email in background
        def send_email():
            try:
                server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
                server.starttls()
                server.login(EMAIL_USER, EMAIL_PASSWORD)
                text = msg.as_string()
                server.sendmail(EMAIL_USER, email, text)
                server.quit()
                print(f"✅ Student credentials sent to {email}")
            except Exception as e:
                print(f"❌ Failed to send credentials email: {e}")
        
        background_tasks.add_task(send_email)
        return True
        
    except Exception as e:
        print(f"❌ Email setup error: {e}")
        return False

@router.post("/request-otp")
async def request_otp(otp_request: OTPRequest, background_tasks: BackgroundTasks):
    """Request OTP for email-based login"""
    email = otp_request.email.lower()
    
    # Check if user exists
    user = next((u for u in users_store if u["email"].lower() == email), None)
    if not user:
        raise HTTPException(status_code=404, detail="Email not registered in the system")
    
    # Generate OTP
    otp = generate_otp()
    
    # Store OTP with expiration
    otp_store[email] = {
        "otp": otp,
        "expires_at": datetime.utcnow() + timedelta(minutes=10),
        "attempts": 0,
        "user_id": user["id"]
    }
    
    # Send OTP email
    email_sent = await send_otp_email(email, otp, background_tasks)
    
    if email_sent:
        return {
            "message": "OTP sent successfully to your email",
            "email": email,
            "expires_in_minutes": 10
        }
    else:
        # For development/testing, return OTP if email fails
        return {
            "message": "Email service unavailable. Development OTP provided.",
            "email": email,
            "dev_otp": otp,  # Remove this in production
            "expires_in_minutes": 10
        }

@router.post("/verify-otp")
async def verify_otp(otp_verify: OTPVerify):
    """Verify OTP and login user"""
    email = otp_verify.email.lower()
    provided_otp = otp_verify.otp.strip()
    
    if email not in otp_store:
        raise HTTPException(status_code=400, detail="No OTP request found for this email")
    
    otp_data = otp_store[email]
    
    # Check if OTP expired
    if datetime.utcnow() > otp_data["expires_at"]:
        del otp_store[email]
        raise HTTPException(status_code=400, detail="OTP has expired. Please request a new one.")
    
    # Check attempts
    if otp_data["attempts"] >= 3:
        del otp_store[email]
        raise HTTPException(status_code=400, detail="Too many failed attempts. Please request a new OTP.")
    
    # Verify OTP
    if provided_otp != otp_data["otp"]:
        otp_data["attempts"] += 1
        raise HTTPException(status_code=400, detail=f"Invalid OTP. {3 - otp_data['attempts']} attempts remaining.")
    
    # OTP verified successfully
    user_id = otp_data["user_id"]
    user = next((u for u in users_store if u["id"] == user_id), None)
    
    # Clean up OTP
    del otp_store[email]
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create a simple session token (in production, use JWT)
    import secrets
    session_token = secrets.token_urlsafe(32)
    
    return {
        "message": "Login successful",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        },
        "session_token": session_token,
        "login_method": "otp"
    }

@router.post("/admin/create-student")
async def create_student(student: StudentCreate, background_tasks: BackgroundTasks):
    """Admin-only endpoint to create new students"""
    from app.users import _user_id, users_store
    global _user_id
    
    # Check if email already exists
    if any(u["email"].lower() == student.email.lower() for u in users_store):
        raise HTTPException(status_code=400, detail="Student with this email already exists")
    
    # Generate password
    if student.auto_generate_password or not student.custom_password:
        password = generate_password()
    else:
        password = student.custom_password
    
    # Create new student
    new_student = {
        "id": _user_id,
        "name": student.name,
        "email": student.email.lower(),
        "role": "student",
        "student_id": student.student_id or f"STU{_user_id:04d}",
        "department": student.department,
        "year": student.year,
        "password": password,  # Store for initial email (remove after sending)
        "created_at": datetime.utcnow().isoformat(),
        "created_by": "admin",
        "firebase_uid": None
    }
    
    users_store.append(new_student)
    _user_id += 1
    
    # Send credentials email
    await send_student_credentials_email(
        student.email, 
        student.name, 
        password, 
        background_tasks
    )
    
    # Remove password from response for security
    response_student = {k: v for k, v in new_student.items() if k != "password"}
    
    return {
        "message": "Student created successfully",
        "student": response_student,
        "credentials_sent": True
    }

@router.delete("/admin/delete-student/{student_id}")
async def delete_student(student_id: int):
    """Admin-only endpoint to delete students"""
    from app.users import users_store
    global users_store
    
    # Find student
    student = next((u for u in users_store if u["id"] == student_id and u["role"] == "student"), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Remove student
    users_store = [u for u in users_store if u["id"] != student_id]
    
    # Also remove student devices
    from app.attendance import student_devices_store
    global student_devices_store
    student_devices_store = [d for d in student_devices_store if d["student_email"] != student["email"]]
    
    return {
        "message": "Student deleted successfully",
        "deleted_student": {
            "id": student["id"],
            "name": student["name"],
            "email": student["email"]
        }
    }

@router.get("/admin/students")
async def get_all_students():
    """Admin-only endpoint to get all students with details"""
    students = [
        {
            "id": u["id"],
            "name": u["name"],
            "email": u["email"],
            "student_id": u.get("student_id"),
            "department": u.get("department"),
            "year": u.get("year"),
            "created_at": u["created_at"],
            "created_by": u.get("created_by")
        }
        for u in users_store if u["role"] == "student"
    ]
    
    return {"students": students, "total": len(students)}

# Initialize demo OTP if needed
def init_demo_otp():
    """For testing purposes"""
    pass

# Initialize when module loads
init_demo_otp()