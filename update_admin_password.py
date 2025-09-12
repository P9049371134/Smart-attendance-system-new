#!/usr/bin/env python3
"""
Script to update the admin password in Firebase
"""

import requests
import json

def update_admin_password():
    """Update the admin password to the correct one"""
    # API endpoint
    url = "http://localhost:8000/auth/update-password"
    
    # Admin credentials
    payload = {
        "email": "pruthvirajpedgaonkar039@gmail.com",
        "new_password": "Pruthviraj@123"
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        if response.status_code == 200:
            print("✅ Admin password updated successfully!")
            print(response.json())
        else:
            print(f"❌ Failed to update password. Status code: {response.status_code}")
            print(response.text)
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the backend service.")
        print("Please make sure the backend is running on port 8000")
        print("Start it with: cd /Users/pruthviraj/smart-attendance/backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    except Exception as e:
        print(f"❌ An error occurred: {str(e)}")

if __name__ == "__main__":
    print("🔐 Updating Admin Password...")
    print("=" * 40)
    update_admin_password()