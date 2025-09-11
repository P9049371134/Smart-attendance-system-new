#!/usr/bin/env python3
"""
Smart Attendance System - Complete Integration Test
=================================================
Tests all components and provides comprehensive status report
"""

import requests
import json
import subprocess
import sys
from datetime import datetime
import time

# Configuration
BACKEND_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:5175"
PI_IP = "100.73.20.56"  # Tailscale IP
TARGET_MAC = "60:ff:9e:3c:dd:28"  # Himanshu's laptop
TARGET_EMAIL = "dandekarhimanshu2006@gmail.com"

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*60)
    print(f"🔧 {title}")
    print("="*60)

def test_backend_connectivity():
    """Test backend server connectivity and basic endpoints"""
    print_section("BACKEND CONNECTIVITY TEST")
    
    try:
        # Test root endpoint
        response = requests.get(f"{BACKEND_URL}/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ Backend server online")
            print(f"   📝 Version: {data.get('version')}")
            print(f"   🎯 Features: {len(data.get('features', []))} active")
            return True
        else:
            print(f"❌ Backend returned {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend connection failed: {e}")
        return False

def test_dashboard_endpoints():
    """Test all dashboard API endpoints"""
    print_section("DASHBOARD API TESTS")
    
    endpoints = {
        "/api/dashboard/stats": "📊 Dashboard Statistics",
        "/api/dashboard/students": "👥 Student Overview", 
        "/api/dashboard/live-detections": "📡 Live Device Detections",
        "/api/dashboard/device-status": "🍓 Pi Device Status",
        "/api/dashboard/alerts": "⚠️ Attendance Alerts"
    }
    
    results = {}
    
    for endpoint, description in endpoints.items():
        try:
            response = requests.get(f"{BACKEND_URL}{endpoint}", timeout=10)
            if response.status_code == 200:
                data = response.json()
                results[endpoint] = {"status": "✅ OK", "data": data}
                print(f"✅ {description} - OK")
                
                # Show key metrics
                if endpoint == "/api/dashboard/stats":
                    stats = data
                    print(f"   👥 Students: {stats.get('total_students', 0)}")
                    print(f"   ✅ Present Today: {stats.get('present_today', 0)}")
                    print(f"   📈 Attendance Rate: {stats.get('attendance_rate', 0)}%")
                    print(f"   📱 Registered Devices: {stats.get('total_devices_registered', 0)}")
                    print(f"   🔍 Recent Detections: {stats.get('recent_detections', 0)}")
                
                elif endpoint == "/api/dashboard/live-detections":
                    detections = data.get('live_detections', [])
                    print(f"   📡 Recent Detections: {len(detections)}")
                    
                    # Check for Himanshu's device
                    for detection in detections:
                        if any(student['email'] == TARGET_EMAIL for student in detection.get('students_detected', [])):
                            print(f"   🎯 TARGET DETECTED: Himanshu's device found!")
                            print(f"      📱 MAC addresses: {detection.get('mac_count', 0)}")
                            print(f"      🔵 Bluetooth devices: {detection.get('bluetooth_count', 0)}")
                            print(f"      ⏰ Last seen: {detection.get('timestamp', 'Unknown')}")
                            break
                    else:
                        print(f"   🔍 Target device not in recent detections")
                
                elif endpoint == "/api/dashboard/device-status":
                    devices = data.get('devices', [])
                    print(f"   🍓 Pi Devices: {len(devices)}")
                    for device in devices:
                        status = device.get('status', 'unknown')
                        scans = device.get('scans_today', 0)
                        print(f"      • {device.get('device_name', 'Unknown')}: {status} ({scans} scans today)")
                        
                elif endpoint == "/api/dashboard/alerts":
                    alerts = data.get('alerts', [])
                    print(f"   ⚠️ Low Attendance Alerts: {len(alerts)}")
                    for alert in alerts:
                        if alert.get('student_email') == TARGET_EMAIL:
                            print(f"      🎯 Himanshu: {alert.get('attendance_rate', 0)}% - {alert.get('severity', 'unknown')} priority")
                            
            else:
                results[endpoint] = {"status": f"❌ Error {response.status_code}", "data": None}
                print(f"❌ {description} - Error {response.status_code}")
                
        except Exception as e:
            results[endpoint] = {"status": f"❌ Exception: {str(e)}", "data": None}
            print(f"❌ {description} - Exception: {e}")
    
    return results

def test_student_detection():
    """Test student device detection specifically"""
    print_section("STUDENT DEVICE DETECTION TEST")
    
    try:
        # Check student devices registry
        response = requests.get(f"{BACKEND_URL}/student-devices", timeout=5)
        if response.status_code == 200:
            devices = response.json()
            print(f"📱 Total registered devices: {len(devices)}")
            
            # Find Himanshu's devices
            himanshu_devices = [d for d in devices if d.get('student_email') == TARGET_EMAIL]
            print(f"🎯 Himanshu's registered devices: {len(himanshu_devices)}")
            
            for device in himanshu_devices:
                print(f"   • {device.get('device_name', 'Unknown')}")
                print(f"     📱 MAC: {device.get('mac_address', 'None')}")
                print(f"     🔵 Bluetooth: {device.get('bluetooth_id', 'None')}")
                print(f"     📅 Registered: {device.get('registered_at', 'Unknown')}")
                
                # Check if target MAC is registered
                if device.get('mac_address') == TARGET_MAC:
                    print(f"   ✅ Target MAC address {TARGET_MAC} is properly registered!")
                    
            return len(himanshu_devices) > 0
        else:
            print(f"❌ Failed to get student devices: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error checking student devices: {e}")
        return False

def test_pi_connectivity():
    """Test Raspberry Pi connectivity via Tailscale"""
    print_section("RASPBERRY PI CONNECTIVITY TEST")
    
    try:
        # Test ping to Pi via Tailscale
        result = subprocess.run(['ping', '-c', '3', PI_IP], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print(f"✅ Pi reachable at {PI_IP}")
            print(f"   📡 Network connectivity confirmed")
            
            # Check if we can get scanner status (if accessible)
            print(f"   🔍 Attempting to check Pi scanner status...")
            
            return True
        else:
            print(f"❌ Pi not reachable at {PI_IP}")
            print(f"   ⚠️ Check Tailscale connection")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"⏰ Ping timeout to {PI_IP}")
        return False
    except Exception as e:
        print(f"❌ Pi connectivity test failed: {e}")
        return False

def test_frontend_status():
    """Test frontend server status"""
    print_section("FRONTEND SERVER TEST")
    
    try:
        response = requests.get(FRONTEND_URL, timeout=10)
        if response.status_code == 200:
            print("✅ Frontend server online")
            print(f"   🌐 Accessible at {FRONTEND_URL}")
            print(f"   📄 React app loading successfully")
            return True
        else:
            print(f"❌ Frontend returned {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Frontend connection failed: {e}")
        print(f"   💡 Make sure frontend is running: npm run dev")
        return False

def run_integration_test():
    """Run a complete integration test"""
    print_section("INTEGRATION TEST")
    
    # Simulate IoT data from Pi
    test_payload = {
        "device_id": "raspberrypi_classroom_1",
        "classroom_id": "CS101",
        "mac_addresses": [TARGET_MAC, "aa:bb:cc:dd:ee:ff"],
        "bluetooth_ids": ["60:ff:9e:3c:dd:29"],
        "rfid_tag": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "api_key": "integration_test_key",
        "device_details": {
            TARGET_MAC: {
                "type": "laptop",
                "name": "Himanshu's Laptop",
                "signal": -45
            }
        }
    }
    
    try:
        print("🧪 Sending test IoT payload...")
        response = requests.post(f"{BACKEND_URL}/api/attendance", 
                               json=test_payload, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ IoT attendance processing successful")
            print(f"   📡 Detection ID: {result.get('detection_id')}")
            print(f"   📋 Attendance records created: {result.get('attendance_records', 0)}")
            print(f"   🎯 Students detected: {result.get('students_detected', [])}")
            
            # Check if Himanshu was detected
            if TARGET_EMAIL in str(result.get('students_detected', [])):
                print(f"   ✅ Himanshu successfully detected and marked present!")
            else:
                print(f"   ⚠️ Himanshu not detected - device may not be registered properly")
            
            return True
        else:
            print(f"❌ IoT processing failed: {response.status_code}")
            print(f"   📄 Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

def generate_status_report():
    """Generate comprehensive system status report"""
    print_section("COMPREHENSIVE SYSTEM STATUS REPORT")
    
    print(f"📅 Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Target Student: {TARGET_EMAIL}")
    print(f"📱 Target Device: {TARGET_MAC}")
    print(f"🍓 Pi Address: {PI_IP}")
    
    # Run all tests
    backend_ok = test_backend_connectivity()
    dashboard_results = test_dashboard_endpoints()
    device_detection_ok = test_student_detection()
    pi_ok = test_pi_connectivity()
    frontend_ok = test_frontend_status()
    integration_ok = run_integration_test()
    
    # Summary
    print_section("FINAL SYSTEM STATUS SUMMARY")
    
    tests = [
        ("Backend Server", backend_ok),
        ("Dashboard APIs", all(r["status"].startswith("✅") for r in dashboard_results.values())),
        ("Device Detection", device_detection_ok),
        ("Pi Connectivity", pi_ok),
        ("Frontend Server", frontend_ok),
        ("Integration Test", integration_ok)
    ]
    
    passed = sum(1 for _, status in tests if status)
    total = len(tests)
    
    print(f"\n📊 OVERALL SYSTEM STATUS: {passed}/{total} components working")
    
    for test_name, status in tests:
        icon = "✅" if status else "❌"
        print(f"   {icon} {test_name}")
    
    if passed == total:
        print("\n🎉 SYSTEM STATUS: EXCELLENT!")
        print("   All components are working perfectly")
        print("   Your Smart Attendance System is fully operational")
    elif passed >= total * 0.8:
        print("\n🟡 SYSTEM STATUS: GOOD")
        print("   Most components working, minor issues detected")
    else:
        print("\n🔴 SYSTEM STATUS: NEEDS ATTENTION")
        print("   Multiple components need troubleshooting")
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    if not backend_ok:
        print("   • Start backend server: cd backend && uvicorn app.main:app --reload")
    if not frontend_ok:
        print("   • Start frontend server: cd frontend && npm run dev")
    if not pi_ok:
        print("   • Check Tailscale connection on Pi")
        print("   • Verify Pi scanner service is running")
    if not device_detection_ok:
        print("   • Register student devices via admin dashboard")
    
    print("\n🔗 QUICK ACCESS LINKS:")
    print(f"   • Admin Dashboard: {FRONTEND_URL}")
    print(f"   • Backend API: {BACKEND_URL}")
    print(f"   • Live Detections: {BACKEND_URL}/api/dashboard/live-detections")
    
    return passed == total

if __name__ == "__main__":
    print("🍓 Smart Attendance System - Complete Integration Test")
    print("=" * 60)
    
    success = generate_status_report()
    
    if success:
        print("\n✨ All systems operational! Your Smart Attendance System is ready for use.")
        sys.exit(0)
    else:
        print("\n⚠️ Some components need attention. Check the recommendations above.")
        sys.exit(1)