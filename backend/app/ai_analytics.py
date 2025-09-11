from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import statistics
from app.users import users_store
from app.attendance import attendance_store

router = APIRouter()

class AIInsight(BaseModel):
    type: str  # "alert", "trend", "recommendation", "summary"
    title: str
    description: str
    severity: str  # "low", "medium", "high"
    data: Optional[Dict] = None

class AttendanceAnalytics(BaseModel):
    student_id: int
    student_name: str
    total_classes: int
    attended: int
    attendance_rate: float
    trend: str  # "improving", "declining", "stable"
    risk_level: str  # "low", "medium", "high"
    insights: List[AIInsight]

def calculate_attendance_trend(records: List[Dict], days: int = 30) -> str:
    """Calculate if attendance is improving, declining, or stable"""
    if len(records) < 5:
        return "insufficient_data"
    
    # Sort by date
    records.sort(key=lambda x: x["timestamp"])
    
    # Split into two halves
    mid_point = len(records) // 2
    first_half = records[:mid_point]
    second_half = records[mid_point:]
    
    first_half_rate = len([r for r in first_half if r["status"] == "present"]) / len(first_half)
    second_half_rate = len([r for r in second_half if r["status"] == "present"]) / len(second_half)
    
    difference = second_half_rate - first_half_rate
    
    if difference > 0.1:
        return "improving"
    elif difference < -0.1:
        return "declining"
    else:
        return "stable"

def generate_student_insights(student_data: Dict, records: List[Dict]) -> List[AIInsight]:
    """Generate AI-powered insights for a student"""
    insights = []
    attendance_rate = student_data["attendance_rate"]
    trend = student_data["trend"]
    
    # Attendance rate insights
    if attendance_rate < 0.75:
        insights.append(AIInsight(
            type="alert",
            title="Low Attendance Alert",
            description=f"Student has {attendance_rate*100:.1f}% attendance, which is below the required 75% threshold.",
            severity="high",
            data={"current_rate": attendance_rate, "required_rate": 0.75}
        ))
    elif attendance_rate < 0.85:
        insights.append(AIInsight(
            type="alert",
            title="Attendance Warning",
            description=f"Student has {attendance_rate*100:.1f}% attendance. Monitor closely to ensure they don't fall below 75%.",
            severity="medium",
            data={"current_rate": attendance_rate}
        ))
    
    # Trend insights
    if trend == "declining":
        insights.append(AIInsight(
            type="trend",
            title="Declining Attendance Pattern",
            description="Student's attendance has been decreasing recently. Consider reaching out to understand any challenges.",
            severity="medium",
            data={"trend": "declining"}
        ))
    elif trend == "improving":
        insights.append(AIInsight(
            type="trend",
            title="Improving Attendance",
            description="Student's attendance has been improving! This is a positive trend to encourage.",
            severity="low",
            data={"trend": "improving"}
        ))
    
    # Behavioral pattern insights
    if len(records) >= 10:
        # Check for patterns in absences
        recent_records = records[-10:]
        consecutive_absences = 0
        max_consecutive = 0
        
        for record in recent_records:
            if record["status"] == "absent":
                consecutive_absences += 1
                max_consecutive = max(max_consecutive, consecutive_absences)
            else:
                consecutive_absences = 0
        
        if max_consecutive >= 3:
            insights.append(AIInsight(
                type="alert",
                title="Consecutive Absences Detected",
                description=f"Student had {max_consecutive} consecutive absences recently. This may indicate a serious issue.",
                severity="high",
                data={"consecutive_absences": max_consecutive}
            ))
    
    # Recommendations
    if attendance_rate < 0.8:
        insights.append(AIInsight(
            type="recommendation",
            title="Intervention Recommended",
            description="Consider scheduling a one-on-one meeting with the student to discuss attendance challenges and provide support.",
            severity="medium",
            data={"action": "intervention"}
        ))
    
    if not insights:
        insights.append(AIInsight(
            type="summary",
            title="Good Standing",
            description=f"Student maintains good attendance at {attendance_rate*100:.1f}%. Continue monitoring for any changes.",
            severity="low",
            data={"status": "good"}
        ))
    
    return insights

def generate_class_summary(analytics: List[AttendanceAnalytics]) -> List[AIInsight]:
    """Generate AI-powered class-wide insights"""
    insights = []
    
    if not analytics:
        return insights
    
    # Calculate class statistics
    attendance_rates = [a.attendance_rate for a in analytics]
    class_average = statistics.mean(attendance_rates)
    
    # Risk analysis
    high_risk_students = [a for a in analytics if a.risk_level == "high"]
    medium_risk_students = [a for a in analytics if a.risk_level == "medium"]
    
    # Class performance insight
    if class_average < 0.75:
        insights.append(AIInsight(
            type="alert",
            title="Class Performance Alert",
            description=f"Class average attendance is {class_average*100:.1f}%, which is below the 75% threshold. Immediate intervention needed.",
            severity="high",
            data={"class_average": class_average, "threshold": 0.75}
        ))
    elif class_average < 0.85:
        insights.append(AIInsight(
            type="alert",
            title="Class Performance Warning",
            description=f"Class average attendance is {class_average*100:.1f}%. Monitor class engagement and motivation.",
            severity="medium",
            data={"class_average": class_average}
        ))
    else:
        insights.append(AIInsight(
            type="summary",
            title="Strong Class Performance",
            description=f"Class maintains excellent average attendance of {class_average*100:.1f}%. Keep up the good work!",
            severity="low",
            data={"class_average": class_average}
        ))
    
    # Risk distribution
    if high_risk_students:
        insights.append(AIInsight(
            type="alert",
            title="High-Risk Students Identified",
            description=f"{len(high_risk_students)} students are at high risk of failing due to poor attendance. Immediate support needed.",
            severity="high",
            data={
                "high_risk_count": len(high_risk_students),
                "students": [s.student_name for s in high_risk_students]
            }
        ))
    
    if medium_risk_students:
        insights.append(AIInsight(
            type="recommendation",
            title="Monitor At-Risk Students",
            description=f"{len(medium_risk_students)} students need closer monitoring to prevent attendance issues.",
            severity="medium",
            data={
                "medium_risk_count": len(medium_risk_students),
                "students": [s.student_name for s in medium_risk_students]
            }
        ))
    
    # Improvement trends
    improving_students = [a for a in analytics if a.trend == "improving"]
    declining_students = [a for a in analytics if a.trend == "declining"]
    
    if improving_students:
        insights.append(AIInsight(
            type="trend",
            title="Positive Trends Detected",
            description=f"{len(improving_students)} students show improving attendance patterns. Acknowledge their progress!",
            severity="low",
            data={"improving_count": len(improving_students)}
        ))
    
    if declining_students:
        insights.append(AIInsight(
            type="trend",
            title="Declining Patterns Alert",
            description=f"{len(declining_students)} students show declining attendance. Early intervention recommended.",
            severity="medium",
            data={"declining_count": len(declining_students)}
        ))
    
    return insights

@router.get("/ai-analytics/student/{student_id}")
async def get_student_ai_analytics(student_id: int, days: int = 30) -> AttendanceAnalytics:
    """Get AI-powered analytics for a specific student"""
    
    # Find student
    student = next((u for u in users_store if u["id"] == student_id and u["role"] == "student"), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Get attendance records
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    student_records = [
        r for r in attendance_store 
        if r["user_id"] == student_id and 
        datetime.fromisoformat(r["timestamp"]) >= cutoff_date
    ]
    
    # Calculate basic stats
    total_classes = len(student_records)
    attended = len([r for r in student_records if r["status"] == "present"])
    attendance_rate = attended / total_classes if total_classes > 0 else 0
    
    # Calculate trend
    trend = calculate_attendance_trend(student_records, days)
    
    # Determine risk level
    if attendance_rate < 0.75:
        risk_level = "high"
    elif attendance_rate < 0.85:
        risk_level = "medium"
    else:
        risk_level = "low"
    
    # Generate insights
    student_data = {
        "attendance_rate": attendance_rate,
        "trend": trend,
        "risk_level": risk_level
    }
    insights = generate_student_insights(student_data, student_records)
    
    return AttendanceAnalytics(
        student_id=student_id,
        student_name=student["name"],
        total_classes=total_classes,
        attended=attended,
        attendance_rate=attendance_rate,
        trend=trend,
        risk_level=risk_level,
        insights=insights
    )

@router.get("/ai-analytics/class")
async def get_class_ai_analytics(days: int = 30):
    """Get AI-powered analytics for the entire class"""
    
    # Get all students
    students = [u for u in users_store if u["role"] == "student"]
    
    # Generate analytics for each student
    analytics = []
    for student in students:
        try:
            student_analytics = await get_student_ai_analytics(student["id"], days)
            analytics.append(student_analytics)
        except:
            continue
    
    # Generate class-wide insights
    class_insights = generate_class_summary(analytics)
    
    return {
        "class_summary": {
            "total_students": len(analytics),
            "class_average": statistics.mean([a.attendance_rate for a in analytics]) if analytics else 0,
            "high_risk_count": len([a for a in analytics if a.risk_level == "high"]),
            "medium_risk_count": len([a for a in analytics if a.risk_level == "medium"]),
            "low_risk_count": len([a for a in analytics if a.risk_level == "low"])
        },
        "student_analytics": analytics,
        "ai_insights": class_insights,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/ai-analytics/recommendations")
async def get_ai_recommendations():
    """Get AI-powered recommendations for teachers and admins"""
    
    # Get class analytics
    class_data = await get_class_ai_analytics()
    
    recommendations = []
    
    # High-level recommendations based on class performance
    class_average = class_data["class_summary"]["class_average"]
    high_risk_count = class_data["class_summary"]["high_risk_count"]
    
    if class_average < 0.75:
        recommendations.append({
            "type": "urgent_action",
            "title": "Class Intervention Required",
            "description": "Consider implementing attendance improvement strategies such as engagement activities, attendance rewards, or addressing underlying issues.",
            "priority": "high"
        })
    
    if high_risk_count > 0:
        recommendations.append({
            "type": "student_support",
            "title": "Individual Student Support",
            "description": f"Schedule individual meetings with {high_risk_count} high-risk students to understand and address their attendance challenges.",
            "priority": "high"
        })
    
    # Technology recommendations
    recommendations.append({
        "type": "system_optimization",
        "title": "Leverage IoT Attendance System",
        "description": "Ensure all students have registered their devices (WiFi MAC and Bluetooth) for accurate automated attendance tracking.",
        "priority": "medium"
    })
    
    return {
        "recommendations": recommendations,
        "generated_at": datetime.utcnow().isoformat()
    }