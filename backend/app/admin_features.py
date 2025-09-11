from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from app.users import users_store
from app.attendance import attendance_store, device_detections_store
from app.devices import devices_store
import csv
import io
import json

router = APIRouter()

class AuditLogEntry(BaseModel):
    id: int
    timestamp: str
    admin_email: str
    action: str
    target_type: str  # "student", "device", "attendance"
    target_id: str
    details: Dict
    ip_address: Optional[str] = None

class SystemStats(BaseModel):
    total_users: int
    total_students: int
    total_teachers: int
    total_admins: int
    total_devices: int
    active_devices: int
    total_attendance_records: int
    attendance_rate_today: float
    low_attendance_students: int
    system_uptime: str

class SecurityAlert(BaseModel):
    id: int
    timestamp: str
    alert_type: str  # "suspicious_login", "device_offline", "api_key_expired"
    severity: str    # "low", "medium", "high", "critical"
    message: str
    resolved: bool = False

# In-memory stores for admin features
audit_logs_store: List[Dict] = []
security_alerts_store: List[Dict] = []
_audit_log_id = 1
_security_alert_id = 1

def log_admin_action(admin_email: str, action: str, target_type: str, target_id: str, details: Dict):
    """Log administrative actions for audit trail"""
    global _audit_log_id
    
    log_entry = {
        "id": _audit_log_id,
        "timestamp": datetime.utcnow().isoformat(),
        "admin_email": admin_email,
        "action": action,
        "target_type": target_type,
        "target_id": target_id,
        "details": details,
        "ip_address": None  # Could be extracted from request
    }
    
    audit_logs_store.append(log_entry)
    _audit_log_id += 1
    
    return log_entry

@router.get("/admin/system-stats", response_model=SystemStats)
async def get_comprehensive_system_stats():
    """Get comprehensive system statistics for admin dashboard"""
    try:
        # Calculate various metrics
        total_users = len(users_store)
        students = [u for u in users_store if u.get("role") == "student"]
        teachers = [u for u in users_store if u.get("role") == "teacher"]
        admins = [u for u in users_store if u.get("role") == "admin"]
        
        total_students = len(students)
        total_teachers = len(teachers)
        total_admins = len(admins)
        
        total_devices = len(devices_store)
        active_devices = len([d for d in devices_store if d.get("status") == "active"])
        
        total_attendance_records = len(attendance_store)
        
        # Calculate today's attendance rate
        today = datetime.utcnow().date()
        today_attendance = [
            r for r in attendance_store 
            if datetime.fromisoformat(r["timestamp"]).date() == today
        ]
        
        present_today = len([r for r in today_attendance if r["status"] == "present"])
        attendance_rate_today = (present_today / total_students * 100) if total_students > 0 else 0
        
        # Count low attendance students
        low_attendance_students = 0
        for student in students:
            student_records = [r for r in attendance_store if r["user_id"] == student["id"]]
            if len(student_records) > 0:
                attended = len([r for r in student_records if r["status"] == "present"])
                attendance_rate = (attended / len(student_records)) * 100
                if attendance_rate < 75:
                    low_attendance_students += 1
        
        return SystemStats(
            total_users=total_users,
            total_students=total_students,
            total_teachers=total_teachers,
            total_admins=total_admins,
            total_devices=total_devices,
            active_devices=active_devices,
            total_attendance_records=total_attendance_records,
            attendance_rate_today=round(attendance_rate_today, 2),
            low_attendance_students=low_attendance_students,
            system_uptime="24h 15m"  # Mock uptime
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating system stats: {str(e)}")

@router.get("/admin/audit-logs")
async def get_audit_logs(limit: int = 50, offset: int = 0):
    """Get audit logs for admin actions"""
    try:
        # Sort by timestamp descending
        sorted_logs = sorted(audit_logs_store, key=lambda x: x["timestamp"], reverse=True)
        
        # Apply pagination
        paginated_logs = sorted_logs[offset:offset + limit]
        
        return {
            "logs": paginated_logs,
            "total": len(audit_logs_store),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching audit logs: {str(e)}")

@router.get("/admin/security-alerts")
async def get_security_alerts(unresolved_only: bool = False):
    """Get security alerts for the system"""
    try:
        alerts = security_alerts_store
        
        if unresolved_only:
            alerts = [a for a in alerts if not a.get("resolved", False)]
        
        # Sort by timestamp descending
        sorted_alerts = sorted(alerts, key=lambda x: x["timestamp"], reverse=True)
        
        return {
            "alerts": sorted_alerts,
            "total": len(sorted_alerts),
            "unresolved": len([a for a in alerts if not a.get("resolved", False)])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching security alerts: {str(e)}")

@router.post("/admin/security-alerts/{alert_id}/resolve")
async def resolve_security_alert(alert_id: int, admin_email: str = "admin@system.com"):
    """Mark a security alert as resolved"""
    try:
        alert = next((a for a in security_alerts_store if a["id"] == alert_id), None)
        if not alert:
            raise HTTPException(status_code=404, detail="Security alert not found")
        
        alert["resolved"] = True
        alert["resolved_at"] = datetime.utcnow().isoformat()
        alert["resolved_by"] = admin_email
        
        # Log the action
        log_admin_action(
            admin_email=admin_email,
            action="resolve_security_alert",
            target_type="security_alert",
            target_id=str(alert_id),
            details={"alert_type": alert["alert_type"]}
        )
        
        return {"message": "Security alert resolved successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error resolving security alert: {str(e)}")

@router.get("/admin/export/attendance")
async def export_attendance_data(
    format: str = "csv",  # csv, json, excel
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    student_id: Optional[int] = None
):
    """Export attendance data in various formats"""
    try:
        # Filter attendance records
        filtered_records = attendance_store.copy()
        
        if date_from:
            date_from_obj = datetime.fromisoformat(date_from).date()
            filtered_records = [
                r for r in filtered_records 
                if datetime.fromisoformat(r["timestamp"]).date() >= date_from_obj
            ]
        
        if date_to:
            date_to_obj = datetime.fromisoformat(date_to).date()
            filtered_records = [
                r for r in filtered_records 
                if datetime.fromisoformat(r["timestamp"]).date() <= date_to_obj
            ]
        
        if student_id:
            filtered_records = [r for r in filtered_records if r["user_id"] == student_id]
        
        # Enrich with user data
        enriched_records = []
        for record in filtered_records:
            user = next((u for u in users_store if u["id"] == record["user_id"]), None)
            enriched_record = {
                **record,
                "student_name": user["name"] if user else "Unknown",
                "student_email": user["email"] if user else "Unknown"
            }
            enriched_records.append(enriched_record)
        
        if format.lower() == "csv":
            # Generate CSV
            output = io.StringIO()
            fieldnames = ["id", "student_name", "student_email", "timestamp", "status", "method", "mac_address"]
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            
            for record in enriched_records:
                writer.writerow({
                    "id": record["id"],
                    "student_name": record["student_name"],
                    "student_email": record["student_email"],
                    "timestamp": record["timestamp"],
                    "status": record["status"],
                    "method": record.get("method", ""),
                    "mac_address": record.get("mac_address", "")
                })
            
            csv_content = output.getvalue()
            output.close()
            
            return {
                "format": "csv",
                "data": csv_content,
                "filename": f"attendance_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                "records_count": len(enriched_records)
            }
        
        elif format.lower() == "json":
            return {
                "format": "json",
                "data": enriched_records,
                "filename": f"attendance_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                "records_count": len(enriched_records)
            }
        
        else:
            raise HTTPException(status_code=400, detail="Unsupported export format")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting attendance data: {str(e)}")

@router.get("/admin/device-health")
async def get_device_health_status():
    """Get comprehensive health status of all IoT devices"""
    try:
        device_health = []
        
        for device in devices_store:
            # Get recent detections for this device
            device_detections = [
                d for d in device_detections_store 
                if d.get("device_id") == device["device_id"]
            ]
            
            # Calculate health metrics
            last_24h = datetime.utcnow() - timedelta(hours=24)
            recent_detections = [
                d for d in device_detections 
                if datetime.fromisoformat(d["timestamp"].replace('Z', '')) > last_24h
            ]
            
            health_score = 100  # Start with perfect health
            
            # Reduce health score based on various factors
            if len(recent_detections) == 0:
                health_score -= 50  # No recent activity
            elif len(recent_detections) < 10:
                health_score -= 20  # Low activity
            
            if device.get("status") != "active":
                health_score -= 30  # Device offline
            
            # Determine health status
            if health_score >= 80:
                health_status = "excellent"
                health_color = "green"
            elif health_score >= 60:
                health_status = "good"
                health_color = "yellow"
            elif health_score >= 40:
                health_status = "poor"
                health_color = "orange"
            else:
                health_status = "critical"
                health_color = "red"
            
            device_health.append({
                "device_id": device["device_id"],
                "device_name": device["device_name"],
                "classroom_id": device["classroom_id"],
                "location": device["location"],
                "status": device.get("status", "unknown"),
                "health_score": health_score,
                "health_status": health_status,
                "health_color": health_color,
                "last_seen": device.get("last_seen"),
                "detections_24h": len(recent_detections),
                "total_detections": len(device_detections),
                "uptime_percentage": min(100, health_score + 10)  # Mock uptime
            })
        
        return {
            "devices": device_health,
            "total_devices": len(device_health),
            "healthy_devices": len([d for d in device_health if d["health_score"] >= 80]),
            "unhealthy_devices": len([d for d in device_health if d["health_score"] < 80]),
            "average_health": sum(d["health_score"] for d in device_health) / len(device_health) if device_health else 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating device health: {str(e)}")

@router.post("/admin/bulk-actions/rotate-api-keys")
async def bulk_rotate_api_keys(admin_email: str = "admin@system.com"):
    """Rotate API keys for all devices (security feature)"""
    try:
        from app.devices import generate_api_key
        
        rotated_devices = []
        
        for device in devices_store:
            old_key = device["api_key"]
            device["api_key"] = generate_api_key()
            
            rotated_devices.append({
                "device_id": device["device_id"],
                "device_name": device["device_name"],
                "old_key_preview": old_key[:8] + "...",
                "new_key": device["api_key"]
            })
            
            # Log the action
            log_admin_action(
                admin_email=admin_email,
                action="rotate_api_key",
                target_type="device",
                target_id=device["device_id"],
                details={"device_name": device["device_name"]}
            )
        
        return {
            "message": f"Successfully rotated API keys for {len(rotated_devices)} devices",
            "rotated_devices": rotated_devices,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error rotating API keys: {str(e)}")

# Initialize some demo audit logs and security alerts
def init_demo_admin_data():
    """Initialize demo data for admin features"""
    global _audit_log_id, _security_alert_id
    
    if len(audit_logs_store) == 0:
        # Add some demo audit logs
        demo_logs = [
            {
                "id": _audit_log_id,
                "timestamp": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
                "admin_email": "admin@test.com",
                "action": "create_device",
                "target_type": "device",
                "target_id": "PI_001",
                "details": {"device_name": "Raspberry Pi - CS Lab 1"},
                "ip_address": "192.168.1.100"
            },
            {
                "id": _audit_log_id + 1,
                "timestamp": (datetime.utcnow() - timedelta(hours=1)).isoformat(),
                "admin_email": "admin@test.com",
                "action": "rotate_api_key",
                "target_type": "device",
                "target_id": "PI_001",
                "details": {"device_name": "Raspberry Pi - CS Lab 1"},
                "ip_address": "192.168.1.100"
            }
        ]
        
        audit_logs_store.extend(demo_logs)
        _audit_log_id += len(demo_logs)
    
    if len(security_alerts_store) == 0:
        # Add some demo security alerts
        demo_alerts = [
            {
                "id": _security_alert_id,
                "timestamp": (datetime.utcnow() - timedelta(minutes=30)).isoformat(),
                "alert_type": "device_offline",
                "severity": "medium",
                "message": "Device PI_002 has been offline for 2 hours",
                "resolved": False
            },
            {
                "id": _security_alert_id + 1,
                "timestamp": (datetime.utcnow() - timedelta(hours=6)).isoformat(),
                "alert_type": "suspicious_login",
                "severity": "high",
                "message": "Multiple failed login attempts from IP 192.168.1.200",
                "resolved": True,
                "resolved_at": (datetime.utcnow() - timedelta(hours=5)).isoformat(),
                "resolved_by": "admin@test.com"
            }
        ]
        
        security_alerts_store.extend(demo_alerts)
        _security_alert_id += len(demo_alerts)

# Initialize demo data
init_demo_admin_data()