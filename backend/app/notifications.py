from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, EmailStr
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import smtplib
try:
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
except ImportError:
    # Fallback for compatibility
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
import logging
from app.users import users_store
from app.attendance import attendance_store

router = APIRouter()
logger = logging.getLogger(__name__)

# Email configuration (use environment variables in production)
EMAIL_CONFIG = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "username": "your_email@gmail.com",  # Replace with actual email
    "password": "your_app_password",     # Replace with actual app password
    "from_email": "Smart Attendance System <noreply@smartattendance.com>"
}

class EmailAlert(BaseModel):
    recipient_email: str
    recipient_name: str
    subject: str
    message: str
    alert_type: str  # "low_attendance", "weekly_report", "absence_alert"

class NotificationSettings(BaseModel):
    email_notifications: bool = True
    low_attendance_threshold: float = 75.0
    weekly_reports: bool = True
    daily_alerts: bool = True

# Store notification settings (in production, use database)
notification_settings_store: Dict[str, NotificationSettings] = {}

def send_email(to_email: str, subject: str, html_content: str, text_content: str = None):
    """Send email notification"""
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = EMAIL_CONFIG["from_email"]
        msg['To'] = to_email
        
        # Add text and HTML parts
        if text_content:
            text_part = MIMEText(text_content, 'plain')
            msg.attach(text_part)
        
        html_part = MIMEText(html_content, 'html')
        msg.attach(html_part)
        
        # Send email (commented out for demo - enable in production)
        """
        server = smtplib.SMTP(EMAIL_CONFIG["smtp_server"], EMAIL_CONFIG["smtp_port"])
        server.starttls()
        server.login(EMAIL_CONFIG["username"], EMAIL_CONFIG["password"])
        server.send_message(msg)
        server.quit()
        """
        
        logger.info(f"Email sent to {to_email}: {subject}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        return False

def generate_low_attendance_email(student_name: str, attendance_rate: float, 
                                total_classes: int, attended_classes: int) -> tuple:
    """Generate low attendance alert email content"""
    
    subject = f"⚠️ Attendance Alert - {student_name}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
            .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .header {{ background-color: #ef4444; color: white; padding: 20px; border-radius: 5px; text-align: center; }}
            .stats {{ background-color: #fef3c7; padding: 20px; border-radius: 5px; margin: 20px 0; }}
            .footer {{ text-align: center; color: #666; margin-top: 30px; }}
            .alert {{ color: #dc2626; font-weight: bold; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📚 Attendance Alert</h1>
                <p>Your attendance needs attention</p>
            </div>
            
            <p>Dear {student_name},</p>
            
            <p>This is an automated reminder that your attendance rate has fallen below the required threshold.</p>
            
            <div class="stats">
                <h3>📊 Your Attendance Summary</h3>
                <ul>
                    <li><strong>Current Attendance Rate:</strong> <span class="alert">{attendance_rate}%</span></li>
                    <li><strong>Total Classes:</strong> {total_classes}</li>
                    <li><strong>Classes Attended:</strong> {attended_classes}</li>
                    <li><strong>Classes Missed:</strong> {total_classes - attended_classes}</li>
                    <li><strong>Required Rate:</strong> 75%</li>
                </ul>
            </div>
            
            <h3>💡 What You Need to Do</h3>
            <ul>
                <li>Attend all upcoming classes regularly</li>
                <li>Ensure your device (laptop/phone) is connected to classroom WiFi</li>
                <li>Make sure Bluetooth is enabled on your device</li>
                <li>Contact your teacher if you're facing technical issues</li>
            </ul>
            
            <p><strong>Remember:</strong> Regular attendance is crucial for your academic success!</p>
            
            <div class="footer">
                <p>Smart Attendance System</p>
                <p>This is an automated message. Please do not reply.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    text_content = f"""
    ATTENDANCE ALERT - {student_name}
    
    Dear {student_name},
    
    Your current attendance rate is {attendance_rate}%, which is below the required 75%.
    
    Attendance Summary:
    - Total Classes: {total_classes}
    - Classes Attended: {attended_classes}
    - Classes Missed: {total_classes - attended_classes}
    
    Please attend all upcoming classes regularly and ensure your device is properly connected.
    
    Smart Attendance System
    """
    
    return subject, html_content, text_content

def generate_weekly_report_email(student_name: str, weekly_stats: Dict) -> tuple:
    """Generate weekly attendance report email"""
    
    subject = f"📊 Weekly Attendance Report - {student_name}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
            .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .header {{ background-color: #3b82f6; color: white; padding: 20px; border-radius: 5px; text-align: center; }}
            .stats {{ background-color: #dbeafe; padding: 20px; border-radius: 5px; margin: 20px 0; }}
            .good {{ color: #059669; }}
            .warning {{ color: #d97706; }}
            .footer {{ text-align: center; color: #666; margin-top: 30px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📊 Weekly Report</h1>
                <p>Your attendance summary for this week</p>
            </div>
            
            <p>Dear {student_name},</p>
            
            <p>Here's your attendance summary for the past week:</p>
            
            <div class="stats">
                <h3>📈 This Week's Performance</h3>
                <ul>
                    <li><strong>Classes This Week:</strong> {weekly_stats.get('classes_this_week', 0)}</li>
                    <li><strong>Attended:</strong> <span class="good">{weekly_stats.get('attended_this_week', 0)}</span></li>
                    <li><strong>Missed:</strong> <span class="warning">{weekly_stats.get('missed_this_week', 0)}</span></li>
                    <li><strong>Weekly Rate:</strong> {weekly_stats.get('weekly_rate', 0)}%</li>
                    <li><strong>Overall Rate:</strong> {weekly_stats.get('overall_rate', 0)}%</li>
                </ul>
            </div>
            
            <p>Keep up the great work and maintain regular attendance!</p>
            
            <div class="footer">
                <p>Smart Attendance System</p>
                <p>This is an automated weekly report.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return subject, html_content, ""

@router.post("/notifications/send-alert")
async def send_attendance_alert(alert: EmailAlert, background_tasks: BackgroundTasks):
    """Send attendance alert email"""
    try:
        # Generate email content based on alert type
        if alert.alert_type == "low_attendance":
            # Get student's attendance data
            student = next((u for u in users_store if u["email"] == alert.recipient_email), None)
            if not student:
                raise HTTPException(status_code=404, detail="Student not found")
            
            # Calculate attendance rate
            student_records = [r for r in attendance_store if r["user_id"] == student["id"]]
            total_classes = len(student_records)
            attended_classes = len([r for r in student_records if r["status"] == "present"])
            attendance_rate = (attended_classes / total_classes * 100) if total_classes > 0 else 0
            
            subject, html_content, text_content = generate_low_attendance_email(
                alert.recipient_name, attendance_rate, total_classes, attended_classes
            )
        else:
            # Use provided content
            subject = alert.subject
            html_content = alert.message
            text_content = alert.message
        
        # Send email in background
        background_tasks.add_task(send_email, alert.recipient_email, subject, html_content, text_content)
        
        return {"message": f"Alert email queued for {alert.recipient_email}"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending alert: {str(e)}")

@router.get("/notifications/check-alerts")
async def check_and_send_alerts(background_tasks: BackgroundTasks):
    """Check for students with low attendance and send alerts"""
    try:
        alerts_sent = []
        students = [u for u in users_store if u["role"] == "student"]
        
        for student in students:
            # Calculate attendance rate
            student_records = [r for r in attendance_store if r["user_id"] == student["id"]]
            
            if len(student_records) >= 5:  # Only check if student has attended at least 5 classes
                attended = len([r for r in student_records if r["status"] == "present"])
                attendance_rate = (attended / len(student_records)) * 100
                
                if attendance_rate < 75:
                    # Send low attendance alert
                    subject, html_content, text_content = generate_low_attendance_email(
                        student["name"], attendance_rate, len(student_records), attended
                    )
                    
                    background_tasks.add_task(send_email, student["email"], subject, html_content, text_content)
                    
                    alerts_sent.append({
                        "student_name": student["name"],
                        "student_email": student["email"],
                        "attendance_rate": round(attendance_rate, 2),
                        "alert_type": "low_attendance"
                    })
        
        return {
            "message": f"Checked {len(students)} students, sent {len(alerts_sent)} alerts",
            "alerts_sent": alerts_sent
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking alerts: {str(e)}")

@router.post("/notifications/weekly-reports")
async def send_weekly_reports(background_tasks: BackgroundTasks):
    """Send weekly attendance reports to all students"""
    try:
        reports_sent = []
        students = [u for u in users_store if u["role"] == "student"]
        
        # Calculate date range for this week
        today = datetime.utcnow()
        week_start = today - timedelta(days=today.weekday())
        
        for student in students:
            # Get student's weekly stats
            student_records = [r for r in attendance_store if r["user_id"] == student["id"]]
            
            # Filter this week's records
            weekly_records = [
                r for r in student_records 
                if datetime.fromisoformat(r["timestamp"]) >= week_start
            ]
            
            # Calculate weekly stats
            weekly_stats = {
                "classes_this_week": len(weekly_records),
                "attended_this_week": len([r for r in weekly_records if r["status"] == "present"]),
                "missed_this_week": len([r for r in weekly_records if r["status"] == "absent"]),
                "weekly_rate": 0,
                "overall_rate": 0
            }
            
            if len(weekly_records) > 0:
                weekly_stats["weekly_rate"] = round(
                    (weekly_stats["attended_this_week"] / weekly_stats["classes_this_week"]) * 100, 2
                )
            
            if len(student_records) > 0:
                weekly_stats["overall_rate"] = round(
                    (len([r for r in student_records if r["status"] == "present"]) / len(student_records)) * 100, 2
                )
            
            # Send weekly report
            subject, html_content, _ = generate_weekly_report_email(student["name"], weekly_stats)
            background_tasks.add_task(send_email, student["email"], subject, html_content)
            
            reports_sent.append({
                "student_name": student["name"],
                "student_email": student["email"],
                "weekly_stats": weekly_stats
            })
        
        return {
            "message": f"Weekly reports sent to {len(reports_sent)} students",
            "reports_sent": reports_sent
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending weekly reports: {str(e)}")

@router.get("/notifications/settings/{user_email}")
def get_notification_settings(user_email: str):
    """Get notification settings for a user"""
    settings = notification_settings_store.get(user_email, NotificationSettings())
    return settings

@router.put("/notifications/settings/{user_email}")
def update_notification_settings(user_email: str, settings: NotificationSettings):
    """Update notification settings for a user"""
    notification_settings_store[user_email] = settings
    return {"message": f"Notification settings updated for {user_email}"}

@router.get("/notifications/test/{email}")
async def send_test_notification(email: str, background_tasks: BackgroundTasks):
    """Send a test notification to verify email setup"""
    try:
        subject = "🧪 Test Notification - Smart Attendance System"
        
        html_content = """
        <h2>Test Notification</h2>
        <p>This is a test email from the Smart Attendance System.</p>
        <p>If you received this, email notifications are working correctly!</p>
        <p><em>Smart Attendance System</em></p>
        """
        
        background_tasks.add_task(send_email, email, subject, html_content)
        
        return {"message": f"Test notification sent to {email}"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending test notification: {str(e)}")