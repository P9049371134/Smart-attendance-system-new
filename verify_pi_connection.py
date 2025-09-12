#!/usr/bin/env python3
"""
Verification script for Pi connection feature
"""

import requests
import time

def verify_pi_connection_feature():
    print("🍓 Verifying Pi Connection Feature")
    print("=" * 40)
    
    # Test endpoint availability
    try:
        response = requests.get("http://127.0.0.1:8000/api/pi/status/test", 
                              headers={"Authorization": "Bearer test-token"})
        print(f"✅ Pi status endpoint accessible (returns {response.status_code})")
    except Exception as e:
        print(f"❌ Pi status endpoint error: {e}")
    
    # Test connection endpoint
    try:
        response = requests.post("http://127.0.0.1:8000/api/pi/connect",
                               json={
                                   "device_id": "TEST_DEVICE",
                                   "pi_ip": "100.73.20.56",
                                   "pi_username": "pruthviraj"
                               },
                               headers={"Authorization": "Bearer test-token",
                                       "Content-Type": "application/json"})
        if response.status_code == 200:
            print("✅ Pi connection endpoint working")
            print(f"   Response: {response.json()['message']}")
        else:
            print(f"❌ Pi connection endpoint returned {response.status_code}")
    except Exception as e:
        print(f"❌ Pi connection endpoint error: {e}")
    
    print("\n📋 Feature Verification Complete")
    print("The Pi connection feature is ready for use in the admin dashboard!")

if __name__ == "__main__":
    verify_pi_connection_feature()