#!/usr/bin/env python3
"""
Demonstration script for the enhanced Smart Attendance System
with persistent database storage and AI analytics
"""

import requests
import json
from datetime import datetime
import time

BASE_URL = "http://127.0.0.1:8000"

def test_api_endpoint(endpoint, method="GET", data=None):
    """Test an API endpoint and return response"""
    try:
        url = f"{BASE_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, f"Status {response.status_code}: {response.text}"
    except Exception as e:
        return False, str(e)

def main():
    print("🚀 Enhanced Smart Attendance System - Database & AI Demo")
    print("=" * 60)
    
    # Test database status
    print("\n📊 1. Testing Database Connection...")
    success, result = test_api_endpoint("/api/enhanced/database/status")
    if success:
        print(f"✅ Database Status: {result['status']}")
        print(f"📁 Database Path: {result['database_path']}")
        print(f"💾 Database Size: {result['database_size_mb']} MB")
        print(f"📋 Table Counts: {json.dumps(result['table_counts'], indent=2)}")
    else:
        print(f"❌ Database Status Error: {result}")
    
    # Test data migration
    print("\n🔄 2. Testing Data Migration...")
    success, result = test_api_endpoint("/api/enhanced/migrate-data", "POST")
    if success:
        print("✅ Data Migration Successful!")
        print(f"📊 Migrated Data: {json.dumps(result['migrated_data'], indent=2)}")
    else:
        print(f"❌ Migration Error: {result}")
    
    # Test AI analytics
    print("\n🤖 3. Testing AI Analytics...")
    success, result = test_api_endpoint("/api/enhanced/students")
    if success:
        print(f"✅ AI Analytics Working! Found {result['total_count']} students")
        if result['students']:
            sample_student = result['students'][0]
            print(f"📝 Sample Student Analysis:")
            print(f"   Name: {sample_student.get('student_name', 'N/A')}")
            print(f"   Attendance Rate: {sample_student.get('attendance_rate', 0)}%")
            print(f"   Risk Score: {sample_student.get('risk_assessment', {}).get('risk_score', 'N/A')}")
            print(f"   AI Summary: {sample_student.get('ai_summary', 'No summary available')[:100]}...")
    else:
        print(f"❌ AI Analytics Error: {result}")
    
    # Test student search
    print("\n🔍 4. Testing Advanced Student Search...")
    search_data = {
        "query": "himanshu",
        "department": None,
        "risk_level": None,
        "attendance_threshold": None
    }
    success, result = test_api_endpoint("/api/enhanced/students/search", "POST", search_data)
    if success:
        print(f"✅ Student Search Working! Found {result['total_found']} results")
        if result['students']:
            for student in result['students'][:3]:  # Show first 3 results
                print(f"   👤 {student['name']} - {student['attendance_rate']}% - {student['risk_level']} Risk")
    else:
        print(f"❌ Search Error: {result}")
    
    # Test analytics dashboard
    print("\n📈 5. Testing Analytics Dashboard...")
    success, result = test_api_endpoint("/api/enhanced/analytics/dashboard")
    if success:
        print("✅ Analytics Dashboard Working!")
        overview = result['overview']
        print(f"   📊 Total Students: {overview['total_students']}")
        print(f"   📊 Present Today: {overview['present_today']}")
        print(f"   📊 Attendance Rate Today: {overview['attendance_rate_today']}%")
        print(f"   📊 At Risk Students: {len(result.get('at_risk_students', []))}")
        
        if result.get('top_performers'):
            print(f"   🏆 Top Performer: {result['top_performers'][0]['name']} ({result['top_performers'][0]['attendance_rate']}%)")
    else:
        print(f"❌ Dashboard Error: {result}")
    
    # Test specific student analytics
    print("\n🎯 6. Testing Individual Student Analytics...")
    # Try to get analytics for the first student we find
    success, students_result = test_api_endpoint("/api/enhanced/students")
    if success and students_result['students']:
        student_id = students_result['students'][0]['student_id']
        success, result = test_api_endpoint(f"/api/enhanced/student/{student_id}/analytics?days_back=30")
        if success:
            print(f"✅ Individual Analytics Working for Student ID {student_id}!")
            print(f"   📝 Student: {result['student_name']}")
            print(f"   📊 Attendance Rate: {result['attendance_rate']}%")
            print(f"   🎯 Risk Score: {result['risk_assessment']['risk_score']}/10")
            print(f"   🔥 Streak: {result['attendance_patterns']['attendance_streak']} days")
            print(f"   🤖 AI Summary: {result['ai_summary'][:150]}...")
        else:
            print(f"❌ Individual Analytics Error: {result}")
    
    print("\n🎉 Demo Complete!")
    print("=" * 60)
    print("✨ Enhanced Features Now Available:")
    print("   • 💾 Persistent SQLite Database Storage")
    print("   • 🤖 AI-Powered Student Analytics")
    print("   • 🔍 Advanced Student Search & Filtering") 
    print("   • 📊 Comprehensive Analytics Dashboard")
    print("   • 🎯 Individual Student Insights")
    print("   • ⚠️ Risk Assessment & Recommendations")
    print("")
    print("🌐 Access Your Enhanced Admin Dashboard:")
    print("   Main Dashboard: http://localhost:5182")
    print("   AI Analytics: http://localhost:5182/ai-analytics")
    print("")
    print("🔑 Login with: dandekarhimanshu2006@gmail.com / password123")

if __name__ == "__main__":
    main()