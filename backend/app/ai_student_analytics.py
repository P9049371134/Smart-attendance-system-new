"""
AI-Powered Student Analytics and Insights
Generates intelligent summaries and recommendations for student attendance patterns
"""

import json
import sqlite3
from datetime import datetime, timedelta, date
from typing import List, Dict, Optional, Any
import statistics
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

class StudentAnalytics:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def generate_student_ai_summary(self, user_id: int, days_back: int = 30) -> Dict[str, Any]:
        """Generate comprehensive AI summary for a specific student"""
        conn = self.db.get_connection()
        
        try:
            # Get student basic info
            student = conn.execute("""
                SELECT u.*, 
                       COUNT(ar.id) as total_records,
                       AVG(CASE WHEN ar.status = 'present' THEN 1.0 ELSE 0.0 END) * 100 as attendance_rate,
                       COUNT(CASE WHEN ar.is_late = 1 THEN 1 END) as late_count,
                       MAX(ar.timestamp) as last_attendance
                FROM users u
                LEFT JOIN attendance_records ar ON u.id = ar.user_id 
                    AND ar.timestamp >= datetime('now', '-{} days')
                WHERE u.id = ? AND u.role = 'student'
                GROUP BY u.id
            """.format(days_back), (user_id,)).fetchone()
            
            if not student:
                return {"error": "Student not found"}
            
            # Get detailed attendance patterns
            attendance_data = conn.execute("""
                SELECT 
                    DATE(timestamp) as attendance_date,
                    status,
                    method,
                    is_late,
                    strftime('%H', timestamp) as hour,
                    strftime('%w', timestamp) as day_of_week
                FROM attendance_records 
                WHERE user_id = ? AND timestamp >= datetime('now', '-{} days')
                ORDER BY timestamp DESC
            """.format(days_back), (user_id,)).fetchall()
            
            # Analyze patterns
            analysis = self._analyze_attendance_patterns(attendance_data)
            
            # Generate AI insights
            ai_insights = self._generate_ai_insights(student, attendance_data, analysis)
            
            # Get class-wise breakdown
            class_breakdown = self._get_class_wise_attendance(user_id, days_back, conn)
            
            # Calculate risk score
            risk_score = self._calculate_risk_score(student, analysis)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(analysis, risk_score)
            
            summary = {
                "student_id": user_id,
                "student_name": student['name'],
                "student_email": student['email'],
                "roll_no": student['roll_no'],
                "department": student['department'],
                "analysis_period_days": days_back,
                "generated_at": datetime.now().isoformat(),
                
                # Core metrics
                "attendance_rate": round(float(student['attendance_rate'] or 0), 2),
                "total_classes": int(student['total_records'] or 0),
                "classes_attended": len([r for r in attendance_data if r['status'] == 'present']),
                "classes_missed": len([r for r in attendance_data if r['status'] == 'absent']),
                "late_arrivals": int(student['late_count'] or 0),
                "last_attendance": student['last_attendance'],
                
                # Pattern analysis
                "attendance_patterns": analysis,
                "class_breakdown": class_breakdown,
                "risk_assessment": {
                    "risk_score": risk_score,
                    "risk_level": self._get_risk_level(risk_score),
                    "risk_factors": self._identify_risk_factors(analysis, student)
                },
                
                # AI-generated content
                "ai_summary": ai_insights['summary'],
                "behavioral_insights": ai_insights['behavior'],
                "performance_trends": ai_insights['trends'],
                "recommendations": recommendations,
                
                # Actionable items
                "alerts": self._generate_alerts(analysis, risk_score),
                "next_actions": self._suggest_next_actions(analysis, risk_score)
            }
            
            # Save to database for caching
            self._save_analytics_to_db(summary, conn)
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating AI summary for student {user_id}: {e}")
            return {"error": str(e)}
        finally:
            conn.close()
    
    def _analyze_attendance_patterns(self, attendance_data: List) -> Dict[str, Any]:
        """Analyze attendance patterns and extract insights"""
        if not attendance_data:
            return {
                "weekly_pattern": {},
                "time_pattern": {},
                "consistency_score": 0,
                "attendance_streak": 0
            }
        
        # Weekly pattern analysis
        day_counts = defaultdict(lambda: {"present": 0, "absent": 0})
        for record in attendance_data:
            day_name = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"][int(record['day_of_week'])]
            day_counts[day_name][record['status']] += 1
        
        weekly_pattern = {}
        for day, counts in day_counts.items():
            total = counts['present'] + counts['absent']
            weekly_pattern[day] = {
                "attendance_rate": round((counts['present'] / total * 100) if total > 0 else 0, 1),
                "total_classes": total
            }
        
        # Time pattern analysis
        hour_counts = defaultdict(lambda: {"present": 0, "absent": 0})
        for record in attendance_data:
            if record['hour']:
                hour = int(record['hour'])
                hour_counts[hour][record['status']] += 1
        
        time_pattern = {}
        for hour, counts in hour_counts.items():
            total = counts['present'] + counts['absent']
            time_pattern[f"{hour:02d}:00"] = {
                "attendance_rate": round((counts['present'] / total * 100) if total > 0 else 0, 1),
                "classes": total
            }
        
        # Consistency score (how consistent is attendance)
        recent_10 = attendance_data[:10]
        present_count = len([r for r in recent_10 if r['status'] == 'present'])
        consistency_score = round((present_count / len(recent_10)) * 100, 1) if recent_10 else 0
        
        # Attendance streak
        streak = 0
        for record in attendance_data:
            if record['status'] == 'present':
                streak += 1
            else:
                break
        
        return {
            "weekly_pattern": weekly_pattern,
            "time_pattern": time_pattern,
            "consistency_score": consistency_score,
            "attendance_streak": streak,
            "total_records_analyzed": len(attendance_data)
        }
    
    def _generate_ai_insights(self, student: Dict, attendance_data: List, analysis: Dict) -> Dict[str, str]:
        """Generate AI-powered insights about student behavior"""
        name = student['name']
        attendance_rate = float(student['attendance_rate'] or 0)
        
        # AI Summary
        if attendance_rate >= 90:
            performance_desc = "excellent"
            behavior_note = f"{name} demonstrates exceptional commitment to academics"
        elif attendance_rate >= 75:
            performance_desc = "good"
            behavior_note = f"{name} shows consistent attendance with room for improvement"
        elif attendance_rate >= 60:
            performance_desc = "concerning"
            behavior_note = f"{name} has irregular attendance patterns that need attention"
        else:
            performance_desc = "critical"
            behavior_note = f"{name} shows poor attendance requiring immediate intervention"
        
        summary = f"{name} has {performance_desc} attendance with {attendance_rate:.1f}% rate over the analyzed period. {behavior_note}."
        
        # Behavioral Insights
        streak = analysis.get('attendance_streak', 0)
        consistency = analysis.get('consistency_score', 0)
        
        if streak >= 5:
            behavior = f"Currently on a {streak}-day attendance streak, showing strong recent engagement."
        elif consistency >= 80:
            behavior = "Shows consistent attendance patterns with reliable class participation."
        elif consistency < 50:
            behavior = "Exhibits irregular attendance patterns with frequent absences."
        else:
            behavior = "Attendance patterns are moderately consistent but could be improved."
        
        # Performance Trends
        late_count = int(student['late_count'] or 0)
        if late_count > 5:
            trends = f"Frequent late arrivals ({late_count} times) indicate possible time management challenges."
        elif late_count > 0:
            trends = f"Occasional lateness ({late_count} times) is manageable but worth monitoring."
        else:
            trends = "Punctual attendance shows good time management and commitment."
        
        return {
            "summary": summary,
            "behavior": behavior,
            "trends": trends
        }
    
    def _get_class_wise_attendance(self, user_id: int, days_back: int, conn) -> Dict[str, Any]:
        """Get attendance breakdown by class/subject"""
        class_data = conn.execute("""
            SELECT 
                cs.class_code,
                cs.classroom_id,
                COUNT(ar.id) as total_classes,
                COUNT(CASE WHEN ar.status = 'present' THEN 1 END) as attended,
                AVG(CASE WHEN ar.status = 'present' THEN 1.0 ELSE 0.0 END) * 100 as rate
            FROM attendance_records ar
            LEFT JOIN class_schedules cs ON ar.class_schedule_id = cs.id
            WHERE ar.user_id = ? AND ar.timestamp >= datetime('now', '-{} days')
            GROUP BY cs.class_code, cs.classroom_id
            ORDER BY rate DESC
        """.format(days_back), (user_id,)).fetchall()
        
        breakdown = {}
        for row in class_data:
            class_code = row['class_code'] or 'Unknown Class'
            breakdown[class_code] = {
                "total_classes": row['total_classes'],
                "attended": row['attended'],
                "attendance_rate": round(float(row['rate'] or 0), 1),
                "classroom": row['classroom_id']
            }
        
        return breakdown
    
    def _calculate_risk_score(self, student: Dict, analysis: Dict) -> float:
        """Calculate risk score (0-10, where 10 is highest risk)"""
        attendance_rate = float(student['attendance_rate'] or 0)
        consistency = analysis.get('consistency_score', 0)
        late_count = int(student['late_count'] or 0)
        
        # Base risk from attendance rate
        if attendance_rate >= 90:
            base_risk = 1
        elif attendance_rate >= 75:
            base_risk = 3
        elif attendance_rate >= 60:
            base_risk = 6
        else:
            base_risk = 9
        
        # Adjust for consistency
        if consistency < 50:
            base_risk += 1
        
        # Adjust for lateness
        if late_count > 5:
            base_risk += 1
        
        return min(10, max(0, base_risk))
    
    def _get_risk_level(self, risk_score: float) -> str:
        """Convert risk score to human-readable level"""
        if risk_score <= 2:
            return "Low"
        elif risk_score <= 5:
            return "Medium"
        elif risk_score <= 7:
            return "High"
        else:
            return "Critical"
    
    def _identify_risk_factors(self, analysis: Dict, student: Dict) -> List[str]:
        """Identify specific risk factors"""
        factors = []
        
        attendance_rate = float(student['attendance_rate'] or 0)
        if attendance_rate < 75:
            factors.append(f"Low attendance rate ({attendance_rate:.1f}%)")
        
        consistency = analysis.get('consistency_score', 0)
        if consistency < 60:
            factors.append(f"Inconsistent attendance pattern ({consistency:.1f}% consistency)")
        
        late_count = int(student['late_count'] or 0)
        if late_count > 3:
            factors.append(f"Frequent late arrivals ({late_count} times)")
        
        streak = analysis.get('attendance_streak', 0)
        if streak == 0:
            factors.append("Recent absence streak")
        
        return factors
    
    def _generate_recommendations(self, analysis: Dict, risk_score: float) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if risk_score >= 7:
            recommendations.extend([
                "Schedule immediate meeting with student and parents",
                "Develop personalized attendance improvement plan",
                "Consider additional academic support if needed"
            ])
        elif risk_score >= 5:
            recommendations.extend([
                "Monitor attendance closely for next 2 weeks",
                "Send weekly attendance reports to parents",
                "Discuss any challenges student may be facing"
            ])
        elif risk_score >= 3:
            recommendations.extend([
                "Acknowledge current performance and encourage consistency",
                "Set goal for 95% attendance rate",
                "Provide positive reinforcement for good attendance"
            ])
        else:
            recommendations.extend([
                "Maintain excellent attendance habits",
                "Consider as positive role model for other students",
                "Acknowledge outstanding commitment"
            ])
        
        consistency = analysis.get('consistency_score', 0)
        if consistency < 70:
            recommendations.append("Work on developing consistent daily routines")
        
        return recommendations
    
    def _generate_alerts(self, analysis: Dict, risk_score: float) -> List[Dict[str, str]]:
        """Generate specific alerts for attention"""
        alerts = []
        
        if risk_score >= 8:
            alerts.append({
                "type": "critical",
                "message": "Student at risk of academic failure due to poor attendance",
                "action_required": "Immediate intervention needed"
            })
        
        streak = analysis.get('attendance_streak', 0)
        if streak == 0:
            alerts.append({
                "type": "warning", 
                "message": "Student has recent absences",
                "action_required": "Check for underlying issues"
            })
        
        return alerts
    
    def _suggest_next_actions(self, analysis: Dict, risk_score: float) -> List[str]:
        """Suggest immediate next actions"""
        actions = []
        
        if risk_score >= 7:
            actions.extend([
                "Contact student immediately",
                "Schedule parent meeting within 3 days",
                "Review academic standing"
            ])
        elif risk_score >= 4:
            actions.extend([
                "Send attendance warning notice",
                "Monitor for next week",
                "Offer support if needed"
            ])
        else:
            actions.append("Continue current positive trend")
        
        return actions
    
    def _save_analytics_to_db(self, summary: Dict, conn):
        """Save analytics summary to database for caching"""
        try:
            conn.execute("""
                INSERT OR REPLACE INTO student_analytics 
                (user_id, analysis_date, attendance_rate, total_classes, attended_classes, 
                 late_arrivals, streak_days, behavior_pattern, ai_summary, recommendations, risk_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                summary['student_id'],
                date.today().isoformat(),
                summary['attendance_rate'],
                summary['total_classes'],
                summary['classes_attended'],
                summary['late_arrivals'],
                summary['attendance_patterns']['attendance_streak'],
                json.dumps(summary['attendance_patterns']),
                summary['ai_summary'],
                json.dumps(summary['recommendations']),
                summary['risk_assessment']['risk_score']
            ))
            conn.commit()
        except Exception as e:
            logger.error(f"Error saving analytics: {e}")
    
    def get_all_students_summary(self, days_back: int = 30) -> List[Dict[str, Any]]:
        """Get AI summary for all students"""
        conn = self.db.get_connection()
        
        try:
            students = conn.execute("""
                SELECT id, name, email, roll_no, department 
                FROM users 
                WHERE role = 'student' AND is_active = 1
            """).fetchall()
            
            summaries = []
            for student in students:
                summary = self.generate_student_ai_summary(student['id'], days_back)
                if 'error' not in summary:
                    summaries.append(summary)
            
            return summaries
            
        except Exception as e:
            logger.error(f"Error generating all students summary: {e}")
            return []
        finally:
            conn.close()
    
    def search_students(self, query: str, filters: Dict = None) -> List[Dict[str, Any]]:
        """Advanced student search with AI insights"""
        conn = self.db.get_connection()
        
        try:
            base_query = """
                SELECT u.*, 
                       sa.attendance_rate, sa.risk_score, sa.ai_summary,
                       COUNT(ar.id) as total_records,
                       MAX(ar.timestamp) as last_attendance
                FROM users u
                LEFT JOIN student_analytics sa ON u.id = sa.user_id AND sa.analysis_date = date('now')
                LEFT JOIN attendance_records ar ON u.id = ar.user_id
                WHERE u.role = 'student' AND u.is_active = 1
            """
            
            params = []
            
            # Add search conditions
            if query:
                base_query += " AND (u.name LIKE ? OR u.email LIKE ? OR u.roll_no LIKE ?)"
                search_pattern = f"%{query}%"
                params.extend([search_pattern, search_pattern, search_pattern])
            
            # Add filters
            if filters:
                if filters.get('department'):
                    base_query += " AND u.department = ?"
                    params.append(filters['department'])
                
                if filters.get('risk_level'):
                    if filters['risk_level'] == 'high':
                        base_query += " AND sa.risk_score >= 7"
                    elif filters['risk_level'] == 'medium':
                        base_query += " AND sa.risk_score BETWEEN 4 AND 6"
                    elif filters['risk_level'] == 'low':
                        base_query += " AND sa.risk_score <= 3"
            
            base_query += " GROUP BY u.id ORDER BY u.name"
            
            results = conn.execute(base_query, params).fetchall()
            
            students = []
            for row in results:
                student = {
                    "id": row['id'],
                    "name": row['name'],
                    "email": row['email'],
                    "roll_no": row['roll_no'],
                    "department": row['department'],
                    "attendance_rate": row['attendance_rate'] or 0,
                    "risk_score": row['risk_score'] or 0,
                    "risk_level": self._get_risk_level(row['risk_score'] or 0),
                    "ai_summary": row['ai_summary'] or "No recent analysis available",
                    "total_records": row['total_records'],
                    "last_attendance": row['last_attendance']
                }
                students.append(student)
            
            return students
            
        except Exception as e:
            logger.error(f"Error searching students: {e}")
            return []
        finally:
            conn.close()

# Global analytics instance
analytics = None

def get_analytics_instance():
    global analytics
    if analytics is None:
        from app.database import db_manager
        analytics = StudentAnalytics(db_manager)
    return analytics