"""
Enhanced API endpoints with database persistence and AI analytics
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
import logging

from app.database import db_manager
from app.ai_student_analytics import get_analytics_instance

router = APIRouter()
logger = logging.getLogger(__name__)

class StudentSearchQuery(BaseModel):
    query: Optional[str] = None
    department: Optional[str] = None
    risk_level: Optional[str] = None  # 'low', 'medium', 'high', 'critical'
    attendance_threshold: Optional[float] = None

class StudentAnalyticsRequest(BaseModel):
    student_id: int
    days_back: int = 30

# Database-backed user management
@router.get("/enhanced/students")
def get_all_students_with_analytics():
    """Get all students with AI analytics"""
    try:
        analytics = get_analytics_instance()
        summaries = analytics.get_all_students_summary(days_back=30)
        
        return {
            "students": summaries,
            "total_count": len(summaries),
            "generated_at": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting students with analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/enhanced/students/search")
def search_students_advanced(search_query: StudentSearchQuery):
    """Advanced student search with AI insights"""
    try:
        analytics = get_analytics_instance()
        
        filters = {}
        if search_query.department:
            filters['department'] = search_query.department
        if search_query.risk_level:
            filters['risk_level'] = search_query.risk_level
        
        results = analytics.search_students(
            query=search_query.query or "",
            filters=filters
        )
        
        # Additional filtering by attendance threshold
        if search_query.attendance_threshold:
            results = [
                s for s in results 
                if s['attendance_rate'] >= search_query.attendance_threshold
            ]
        
        return {
            "students": results,
            "total_found": len(results),
            "search_query": search_query.query,
            "filters_applied": filters,
            "searched_at": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error searching students: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/enhanced/student/{student_id}/analytics")
def get_student_ai_analytics(student_id: int, days_back: int = Query(30, ge=7, le=365)):
    """Get comprehensive AI analytics for a specific student"""
    try:
        analytics = get_analytics_instance()
        summary = analytics.generate_student_ai_summary(student_id, days_back)
        
        if 'error' in summary:
            raise HTTPException(status_code=404, detail=summary['error'])
        
        return summary
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting student analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/enhanced/student/{student_id}/profile")
def get_complete_student_profile(student_id: int):
    """Get complete student profile with all related data"""
    conn = db_manager.get_connection()
    
    try:
        # Get student basic info
        student = conn.execute("""
            SELECT * FROM users WHERE id = ? AND role = 'student'
        """, (student_id,)).fetchone()
        
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Get student devices
        devices = conn.execute("""
            SELECT * FROM student_devices WHERE user_id = ?
        """, (student_id,)).fetchall()
        
        # Get recent attendance (last 50 records)
        recent_attendance = conn.execute("""
            SELECT ar.*, cs.class_code, cs.classroom_id
            FROM attendance_records ar
            LEFT JOIN class_schedules cs ON ar.class_schedule_id = cs.id
            WHERE ar.user_id = ?
            ORDER BY ar.timestamp DESC
            LIMIT 50
        """, (student_id,)).fetchall()
        
        # Get AI analytics
        analytics = get_analytics_instance()
        ai_summary = analytics.generate_student_ai_summary(student_id, 30)
        
        profile = {
            "student_info": dict(student),
            "registered_devices": [dict(device) for device in devices],
            "recent_attendance": [dict(record) for record in recent_attendance],
            "ai_analytics": ai_summary if 'error' not in ai_summary else None,
            "profile_generated_at": datetime.now().isoformat()
        }
        
        return profile
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting student profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@router.get("/enhanced/analytics/dashboard")
def get_analytics_dashboard():
    """Get comprehensive analytics dashboard"""
    conn = db_manager.get_connection()
    
    try:
        # Overall statistics
        stats = conn.execute("""
            SELECT 
                COUNT(CASE WHEN role = 'student' THEN 1 END) as total_students,
                COUNT(CASE WHEN role = 'teacher' THEN 1 END) as total_teachers,
                COUNT(CASE WHEN role = 'admin' THEN 1 END) as total_admins
            FROM users WHERE is_active = 1
        """).fetchone()
        
        # Attendance statistics for today
        today_stats = conn.execute("""
            SELECT 
                COUNT(*) as total_records_today,
                COUNT(CASE WHEN status = 'present' THEN 1 END) as present_today,
                COUNT(CASE WHEN status = 'absent' THEN 1 END) as absent_today,
                COUNT(CASE WHEN is_late = 1 THEN 1 END) as late_today
            FROM attendance_records 
            WHERE DATE(timestamp) = DATE('now')
        """).fetchone()
        
        # Risk distribution
        risk_distribution = conn.execute("""
            SELECT 
                CASE 
                    WHEN risk_score <= 2 THEN 'low'
                    WHEN risk_score <= 5 THEN 'medium'
                    WHEN risk_score <= 7 THEN 'high'
                    ELSE 'critical'
                END as risk_level,
                COUNT(*) as count
            FROM student_analytics 
            WHERE analysis_date = DATE('now')
            GROUP BY risk_level
        """).fetchall()
        
        # Top performing students
        top_performers = conn.execute("""
            SELECT u.name, u.email, sa.attendance_rate, sa.ai_summary
            FROM users u
            JOIN student_analytics sa ON u.id = sa.user_id
            WHERE u.role = 'student' AND sa.analysis_date = DATE('now')
            ORDER BY sa.attendance_rate DESC
            LIMIT 5
        """).fetchall()
        
        # Students needing attention
        at_risk_students = conn.execute("""
            SELECT u.name, u.email, sa.attendance_rate, sa.risk_score, sa.ai_summary
            FROM users u
            JOIN student_analytics sa ON u.id = sa.user_id
            WHERE u.role = 'student' AND sa.analysis_date = DATE('now') AND sa.risk_score >= 6
            ORDER BY sa.risk_score DESC
            LIMIT 10
        """).fetchall()
        
        # Recent activity
        recent_activity = conn.execute("""
            SELECT u.name, ar.timestamp, ar.status, ar.method, cs.class_code
            FROM attendance_records ar
            JOIN users u ON ar.user_id = u.id
            LEFT JOIN class_schedules cs ON ar.class_schedule_id = cs.id
            ORDER BY ar.timestamp DESC
            LIMIT 20
        """).fetchall()
        
        dashboard = {
            "overview": {
                "total_students": stats['total_students'],
                "total_teachers": stats['total_teachers'],
                "total_admins": stats['total_admins'],
                "records_today": today_stats['total_records_today'],
                "present_today": today_stats['present_today'],
                "absent_today": today_stats['absent_today'],
                "late_today": today_stats['late_today'],
                "attendance_rate_today": round(
                    (today_stats['present_today'] / max(1, today_stats['total_records_today'])) * 100, 2
                )
            },
            "risk_distribution": {
                row['risk_level']: row['count'] for row in risk_distribution
            },
            "top_performers": [dict(row) for row in top_performers],
            "at_risk_students": [dict(row) for row in at_risk_students],
            "recent_activity": [dict(row) for row in recent_activity],
            "generated_at": datetime.now().isoformat()
        }
        
        return dashboard
        
    except Exception as e:
        logger.error(f"Error generating analytics dashboard: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@router.post("/enhanced/migrate-data")
def migrate_existing_data():
    """Migrate existing in-memory data to database"""
    try:
        # Import existing stores
        from app.users import users_store
        from app.attendance import attendance_store
        from app.devices import devices_store
        from app.class_schedule import class_schedules_store
        
        memory_data = {
            'users': users_store,
            'attendance': attendance_store,
            'devices': devices_store,
            'schedules': class_schedules_store
        }
        
        db_manager.migrate_from_memory_stores(memory_data)
        
        return {
            "message": "Data migration completed successfully",
            "migrated_data": {
                "users": len(users_store),
                "attendance_records": len(attendance_store),
                "devices": len(devices_store),
                "schedules": len(class_schedules_store)
            },
            "migrated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error migrating data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/enhanced/database/status")
def get_database_status():
    """Get database status and statistics"""
    conn = db_manager.get_connection()
    
    try:
        # Count records in each table
        tables = [
            'users', 'student_devices', 'iot_devices', 'classes', 
            'class_schedules', 'attendance_records', 'device_detections', 
            'student_analytics', 'audit_logs'
        ]
        
        counts = {}
        for table in tables:
            try:
                result = conn.execute(f"SELECT COUNT(*) as count FROM {table}").fetchone()
                counts[table] = result['count']
            except Exception as e:
                counts[table] = f"Error: {e}"
        
        # Get database file size
        import os
        db_size = os.path.getsize(db_manager.db_path) if os.path.exists(db_manager.db_path) else 0
        
        return {
            "database_path": str(db_manager.db_path),
            "database_size_bytes": db_size,
            "database_size_mb": round(db_size / (1024 * 1024), 2),
            "table_counts": counts,
            "status": "healthy",
            "checked_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error checking database status: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@router.post("/enhanced/analytics/refresh")
def refresh_all_analytics():
    """Refresh AI analytics for all students"""
    try:
        analytics = get_analytics_instance()
        summaries = analytics.get_all_students_summary(days_back=30)
        
        return {
            "message": "Analytics refreshed successfully",
            "students_processed": len(summaries),
            "refreshed_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error refreshing analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))