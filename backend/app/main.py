from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.auth import router as auth_router
from app.users import router as users_router
from app.attendance import router as attendance_router
from app.devices import router as devices_router
from app.otp_auth import router as otp_router
from app.ai_analytics import router as ai_router
from app.dashboard import router as dashboard_router
from app.notifications import router as notifications_router
from app.admin_features import router as admin_router
from app.classes import router as classes_router
from app.attendance_rules import router as attendance_rules_router
from app.class_schedule import router as class_schedule_router
from app.comprehensive_admin import router as comprehensive_admin_router
from app.enhanced_api import router as enhanced_api_router
from app.pi_connection import router as pi_connection_router
from datetime import datetime

app = FastAPI(title="Smart Attendance System", version="2.0.0", description="Complete IoT-based Hybrid Attendance System with AI Analytics")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://localhost:5180", "http://localhost:5182", "http://127.0.0.1:5173", "http://127.0.0.1:5174", "http://127.0.0.1:5175", "http://127.0.0.1:5180", "http://127.0.0.1:5182", "https://*.railway.app", "https://*.herokuapp.com", "https://*.onrender.com", "https://*.vercel.app", "https://*.ondigitalocean.app", "https://*.run.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(users_router, prefix="", tags=["users"])
app.include_router(attendance_router, prefix="", tags=["attendance"])
app.include_router(devices_router, prefix="", tags=["devices"])
app.include_router(otp_router, prefix="/otp", tags=["otp-auth"])
app.include_router(ai_router, prefix="/api", tags=["ai-analytics"])
app.include_router(dashboard_router, prefix="/api", tags=["dashboard"])
app.include_router(notifications_router, prefix="/api", tags=["notifications"])
app.include_router(admin_router, prefix="/api/admin", tags=["admin"])
app.include_router(classes_router, prefix="/api", tags=["classes"])
app.include_router(attendance_rules_router, prefix="/api", tags=["attendance-rules"])
app.include_router(class_schedule_router, prefix="/api", tags=["class-schedule"])
app.include_router(comprehensive_admin_router, prefix="/api", tags=["comprehensive-admin"])
app.include_router(enhanced_api_router, prefix="/api", tags=["enhanced-features"])
app.include_router(pi_connection_router, prefix="/api", tags=["pi-connection"])
app.include_router(admin_router, prefix="/api", tags=["admin-features"])

# Temporary demo endpoint for testing live detections
from app.attendance import device_detections_store

@app.post("/demo/add-live-detection")
def add_demo_live_detection():
    """Add a demo detection for testing live feed"""
    detection_id = len(device_detections_store) + 100
    
    demo_detection = {
        "id": detection_id,
        "device_id": "PI_HIMANSHU_DEMO",
        "classroom_id": "ROOM_A_101",
        "mac_addresses": ["60:ff:9e:3c:dd:28"],
        "bluetooth_ids": ["LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29"],
        "rfid_tag": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "processed_at": datetime.utcnow().isoformat(),
        "device_details": {
            "60:ff:9e:3c:dd:28": "Himanshu's Laptop - Live Demo Detection!"
        },
        "class_info": {"is_valid_time": True, "message": "Demo detection"}
    }
    
    device_detections_store.append(demo_detection)
    return {"message": "Demo detection added", "detection_id": detection_id}

@app.get("/")
def root():
    return {
        "message": "✅ Smart Attendance System v2.0 - Complete IoT Solution", 
        "version": "2.0.0",
        "features": [
            "🍓 Raspberry Pi Real-time Scanning",
            "📧 OTP-based Authentication", 
            "👥 Comprehensive Admin Management",
            "🤖 AI-powered Analytics",
            "📊 Advanced Dashboards",
            "🔐 Hybrid Attendance Verification",
            "🔑 Security & Audit Features",
            "📈 Export & Reporting Tools"
        ]
    }