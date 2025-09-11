"""
SQLite Database Manager for Smart Attendance System
Provides persistent data storage and AI analytics capabilities
"""

import sqlite3
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str = "smart_attendance.db"):
        self.db_path = Path(db_path)
        self.init_database()
    
    def get_connection(self):
        """Get database connection with row factory"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        return conn
    
    def init_database(self):
        """Initialize database with all required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Users table (students, teachers, admins)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    role TEXT NOT NULL DEFAULT 'student',
                    roll_no TEXT,
                    class_name TEXT,
                    department TEXT,
                    year INTEGER,
                    phone TEXT,
                    employee_id TEXT,
                    subject TEXT,
                    parent_email TEXT,
                    firebase_uid TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    last_login DATETIME,
                    is_active BOOLEAN DEFAULT 1,
                    profile_data TEXT  -- JSON for additional fields
                )
            """)
            
            # Student devices table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS student_devices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    device_name TEXT NOT NULL,
                    device_type TEXT NOT NULL DEFAULT 'phone',
                    mac_address TEXT,
                    bluetooth_id TEXT,
                    rfid_tag TEXT,
                    is_primary BOOLEAN DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    last_detected DATETIME,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            """)
            
            # IoT devices table (Raspberry Pi devices)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS iot_devices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    device_id TEXT UNIQUE NOT NULL,
                    device_name TEXT NOT NULL,
                    classroom_id TEXT NOT NULL,
                    classroom_name TEXT NOT NULL,
                    location TEXT NOT NULL,
                    description TEXT,
                    api_key TEXT NOT NULL,
                    status TEXT DEFAULT 'active',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    last_seen DATETIME,
                    health_status TEXT DEFAULT 'healthy'
                )
            """)
            
            # Classes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS classes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    class_code TEXT UNIQUE NOT NULL,
                    class_name TEXT NOT NULL,
                    department TEXT NOT NULL,
                    semester TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    room_number TEXT,
                    capacity INTEGER,
                    schedule TEXT,
                    description TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Class schedules table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS class_schedules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    class_id INTEGER NOT NULL,
                    class_code TEXT NOT NULL,
                    day_of_week TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT NOT NULL,
                    duration_minutes INTEGER NOT NULL,
                    classroom_id TEXT NOT NULL,
                    teacher_id INTEGER,
                    is_active BOOLEAN DEFAULT 1,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (class_id) REFERENCES classes (id),
                    FOREIGN KEY (teacher_id) REFERENCES users (id)
                )
            """)
            
            # Attendance records table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS attendance_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    class_schedule_id INTEGER,
                    timestamp DATETIME NOT NULL,
                    status TEXT NOT NULL DEFAULT 'present',
                    method TEXT,  -- 'wifi', 'bluetooth', 'rfid', 'manual'
                    device_id TEXT,
                    classroom_id TEXT,
                    duration_minutes INTEGER,
                    mac_address TEXT,
                    bluetooth_id TEXT,
                    rfid_tag TEXT,
                    confidence_score REAL DEFAULT 1.0,
                    is_late BOOLEAN DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    FOREIGN KEY (class_schedule_id) REFERENCES class_schedules (id)
                )
            """)
            
            # Device detections table (raw detection data)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS device_detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    device_id TEXT NOT NULL,
                    classroom_id TEXT NOT NULL,
                    detection_data TEXT NOT NULL,  -- JSON
                    mac_addresses TEXT,  -- JSON array
                    bluetooth_ids TEXT,  -- JSON array
                    rfid_tags TEXT,     -- JSON array
                    timestamp DATETIME NOT NULL,
                    processed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    students_detected INTEGER DEFAULT 0,
                    class_validation TEXT  -- JSON for class time validation
                )
            """)
            
            # Student analytics table (AI-generated insights)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS student_analytics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    analysis_date DATE NOT NULL,
                    attendance_rate REAL NOT NULL DEFAULT 0.0,
                    total_classes INTEGER DEFAULT 0,
                    attended_classes INTEGER DEFAULT 0,
                    late_arrivals INTEGER DEFAULT 0,
                    early_departures INTEGER DEFAULT 0,
                    streak_days INTEGER DEFAULT 0,
                    behavior_pattern TEXT,  -- JSON
                    ai_summary TEXT,        -- AI-generated summary
                    recommendations TEXT,   -- AI recommendations
                    risk_score REAL DEFAULT 0.0,
                    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    UNIQUE(user_id, analysis_date)
                )
            """)
            
            # System audit logs
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    admin_user_id INTEGER,
                    action TEXT NOT NULL,
                    target_type TEXT NOT NULL,
                    target_id TEXT NOT NULL,
                    details TEXT,  -- JSON
                    ip_address TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (admin_user_id) REFERENCES users (id)
                )
            """)
            
            # Create indexes for better performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users (email)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_role ON users (role)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_attendance_user_date ON attendance_records (user_id, timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_detections_timestamp ON device_detections (timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_analytics_user_date ON student_analytics (user_id, analysis_date)")
            
            conn.commit()
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def migrate_from_memory_stores(self, memory_data: Dict):
        """Migrate existing in-memory data to database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Migrate users
            if 'users' in memory_data:
                for user in memory_data['users']:
                    cursor.execute("""
                        INSERT OR REPLACE INTO users 
                        (id, name, email, role, created_at) 
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        user.get('id'),
                        user.get('name'),
                        user.get('email'),
                        user.get('role', 'student'),
                        user.get('created_at', datetime.utcnow().isoformat())
                    ))
            
            # Migrate attendance records
            if 'attendance' in memory_data:
                for record in memory_data['attendance']:
                    cursor.execute("""
                        INSERT OR REPLACE INTO attendance_records 
                        (id, user_id, timestamp, status, method, mac_address) 
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        record.get('id'),
                        record.get('user_id'),
                        record.get('timestamp'),
                        record.get('status', 'present'),
                        record.get('method'),
                        record.get('mac_address')
                    ))
            
            # Migrate devices
            if 'devices' in memory_data:
                for device in memory_data['devices']:
                    cursor.execute("""
                        INSERT OR REPLACE INTO iot_devices 
                        (id, device_id, device_name, classroom_id, classroom_name, location, api_key, status, created_at) 
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        device.get('id'),
                        device.get('device_id'),
                        device.get('device_name'),
                        device.get('classroom_id'),
                        device.get('classroom_name'),
                        device.get('location'),
                        device.get('api_key'),
                        device.get('status', 'active'),
                        device.get('created_at', datetime.utcnow().isoformat())
                    ))
            
            conn.commit()
            logger.info("Successfully migrated memory data to database")
            
        except Exception as e:
            logger.error(f"Error migrating data: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()

# Global database instance
db_manager = DatabaseManager()