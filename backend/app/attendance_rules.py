from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

router = APIRouter()

# In-memory attendance rules store
attendance_rules_store: Dict[str, Dict] = {
    "default": {
        "id": "default",
        "rule_name": "Default Attendance Policy",
        "detection_priority": ["wifi", "bluetooth", "rfid"],
        "minimum_detection_time": 15,  # minutes
        "attendance_threshold": 75.0,  # percentage
        "late_threshold": 10,  # minutes after class start
        "early_leave_threshold": 10,  # minutes before class end
        "multi_step_verification": True,
        "backup_methods_enabled": True,
        "rfid_backup_only": False,
        "teacher_override_allowed": True,
        "auto_mark_absent_after": 30,  # minutes
        "grace_period": 5,  # minutes
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
}

class AttendanceRuleIn(BaseModel):
    rule_name: str
    detection_priority: List[str] = ["wifi", "bluetooth", "rfid"]
    minimum_detection_time: int = 15
    attendance_threshold: float = 75.0
    late_threshold: int = 10
    early_leave_threshold: int = 10
    multi_step_verification: bool = True
    backup_methods_enabled: bool = True
    rfid_backup_only: bool = False
    teacher_override_allowed: bool = True
    auto_mark_absent_after: int = 30
    grace_period: int = 5

class AttendanceRuleOut(BaseModel):
    id: str
    rule_name: str
    detection_priority: List[str]
    minimum_detection_time: int
    attendance_threshold: float
    late_threshold: int
    early_leave_threshold: int
    multi_step_verification: bool
    backup_methods_enabled: bool
    rfid_backup_only: bool
    teacher_override_allowed: bool
    auto_mark_absent_after: int
    grace_period: int
    created_at: str
    updated_at: str

class AttendancePolicy(BaseModel):
    policy_name: str
    description: str
    rules: AttendanceRuleOut
    applicable_classes: List[str] = []
    applicable_departments: List[str] = []

@router.get("/attendance-rules", response_model=List[AttendanceRuleOut])
def get_attendance_rules():
    """Get all attendance rules"""
    return [AttendanceRuleOut(**rule) for rule in attendance_rules_store.values()]

@router.get("/attendance-rules/{rule_id}", response_model=AttendanceRuleOut)
def get_attendance_rule(rule_id: str):
    """Get specific attendance rule"""
    rule = attendance_rules_store.get(rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Attendance rule not found")
    return AttendanceRuleOut(**rule)

@router.post("/attendance-rules", response_model=AttendanceRuleOut)
def create_attendance_rule(rule: AttendanceRuleIn):
    """Create new attendance rule"""
    rule_id = rule.rule_name.lower().replace(" ", "_")
    
    if rule_id in attendance_rules_store:
        raise HTTPException(status_code=400, detail="Rule with this name already exists")
    
    new_rule = {
        "id": rule_id,
        **rule.dict(),
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    attendance_rules_store[rule_id] = new_rule
    return AttendanceRuleOut(**new_rule)

@router.put("/attendance-rules/{rule_id}", response_model=AttendanceRuleOut)
def update_attendance_rule(rule_id: str, rule: AttendanceRuleIn):
    """Update attendance rule"""
    if rule_id not in attendance_rules_store:
        raise HTTPException(status_code=404, detail="Attendance rule not found")
    
    updated_rule = {
        **attendance_rules_store[rule_id],
        **rule.dict(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    attendance_rules_store[rule_id] = updated_rule
    return AttendanceRuleOut(**updated_rule)

@router.delete("/attendance-rules/{rule_id}")
def delete_attendance_rule(rule_id: str):
    """Delete attendance rule"""
    if rule_id not in attendance_rules_store:
        raise HTTPException(status_code=404, detail="Attendance rule not found")
    
    if rule_id == "default":
        raise HTTPException(status_code=400, detail="Cannot delete default rule")
    
    del attendance_rules_store[rule_id]
    return {"message": "Attendance rule deleted successfully"}

@router.get("/attendance-policies")
def get_attendance_policies():
    """Get all attendance policies with their rules"""
    policies = []
    
    for rule_id, rule in attendance_rules_store.items():
        policy = AttendancePolicy(
            policy_name=rule["rule_name"],
            description=f"Attendance policy: {rule['rule_name']}",
            rules=AttendanceRuleOut(**rule),
            applicable_classes=[],  # Could be enhanced with actual mappings
            applicable_departments=[]
        )
        policies.append(policy)
    
    return {"policies": policies}

@router.post("/attendance-rules/validate")
def validate_attendance_detection(detection_data: Dict):
    """Validate attendance detection based on current rules"""
    rule = attendance_rules_store.get("default")
    
    detection_method = detection_data.get("method", "wifi")
    detection_time = detection_data.get("detection_time", 0)
    class_start_time = detection_data.get("class_start_time")
    
    result = {
        "valid": False,
        "status": "absent",
        "reason": "",
        "method_used": detection_method,
        "applied_rule": rule["rule_name"]
    }
    
    # Check if method is in priority list
    if detection_method not in rule["detection_priority"]:
        result["reason"] = f"Detection method '{detection_method}' not in priority list"
        return result
    
    # Check minimum detection time
    if detection_time < rule["minimum_detection_time"]:
        result["reason"] = f"Detection time {detection_time} minutes is below minimum {rule['minimum_detection_time']} minutes"
        return result
    
    # Check if late (if class start time provided)
    if class_start_time:
        # Simplified late check (would need proper time parsing in production)
        late_minutes = detection_data.get("late_minutes", 0)
        
        if late_minutes > rule["late_threshold"]:
            result["status"] = "late"
            result["reason"] = f"Marked late: {late_minutes} minutes after class start"
        else:
            result["status"] = "present"
            result["reason"] = "On time attendance"
    else:
        result["status"] = "present"
        result["reason"] = "Valid attendance detection"
    
    result["valid"] = True
    return result

@router.get("/attendance-rules/priority-methods")
def get_detection_priority():
    """Get current detection method priority"""
    rule = attendance_rules_store.get("default")
    
    return {
        "priority_order": rule["detection_priority"],
        "descriptions": {
            "wifi": "Primary method - WiFi MAC address scanning",
            "bluetooth": "Secondary method - Bluetooth device scanning", 
            "rfid": "Backup method - RFID card scanning (requires teacher approval)"
        },
        "current_policy": rule["rule_name"],
        "multi_step_verification": rule["multi_step_verification"],
        "backup_methods_enabled": rule["backup_methods_enabled"]
    }

@router.post("/attendance-rules/set-priority")
def set_detection_priority(priority_data: Dict):
    """Set detection method priority order"""
    new_priority = priority_data.get("priority_order", ["wifi", "bluetooth", "rfid"])
    
    # Validate priority methods
    valid_methods = ["wifi", "bluetooth", "rfid", "manual"]
    for method in new_priority:
        if method not in valid_methods:
            raise HTTPException(status_code=400, detail=f"Invalid detection method: {method}")
    
    # Update default rule
    rule = attendance_rules_store.get("default")
    rule["detection_priority"] = new_priority
    rule["updated_at"] = datetime.utcnow().isoformat()
    
    return {
        "message": "Detection priority updated successfully",
        "new_priority": new_priority,
        "updated_at": rule["updated_at"]
    }

@router.get("/attendance-rules/thresholds")
def get_attendance_thresholds():
    """Get current attendance thresholds and limits"""
    rule = attendance_rules_store.get("default")
    
    return {
        "attendance_threshold": rule["attendance_threshold"],
        "minimum_detection_time": rule["minimum_detection_time"],
        "late_threshold": rule["late_threshold"],
        "early_leave_threshold": rule["early_leave_threshold"],
        "auto_mark_absent_after": rule["auto_mark_absent_after"],
        "grace_period": rule["grace_period"],
        "policy_name": rule["rule_name"]
    }

@router.post("/attendance-rules/set-thresholds")
def set_attendance_thresholds(threshold_data: Dict):
    """Set attendance thresholds and time limits"""
    rule = attendance_rules_store.get("default")
    
    # Update thresholds
    if "attendance_threshold" in threshold_data:
        rule["attendance_threshold"] = threshold_data["attendance_threshold"]
    
    if "minimum_detection_time" in threshold_data:
        rule["minimum_detection_time"] = threshold_data["minimum_detection_time"]
    
    if "late_threshold" in threshold_data:
        rule["late_threshold"] = threshold_data["late_threshold"]
    
    if "early_leave_threshold" in threshold_data:
        rule["early_leave_threshold"] = threshold_data["early_leave_threshold"]
    
    if "auto_mark_absent_after" in threshold_data:
        rule["auto_mark_absent_after"] = threshold_data["auto_mark_absent_after"]
    
    if "grace_period" in threshold_data:
        rule["grace_period"] = threshold_data["grace_period"]
    
    rule["updated_at"] = datetime.utcnow().isoformat()
    
    return {
        "message": "Attendance thresholds updated successfully",
        "updated_thresholds": {
            "attendance_threshold": rule["attendance_threshold"],
            "minimum_detection_time": rule["minimum_detection_time"],
            "late_threshold": rule["late_threshold"],
            "early_leave_threshold": rule["early_leave_threshold"],
            "auto_mark_absent_after": rule["auto_mark_absent_after"],
            "grace_period": rule["grace_period"]
        },
        "updated_at": rule["updated_at"]
    }