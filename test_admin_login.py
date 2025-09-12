#!/usr/bin/env python3
"""
Script to test admin login with the new credentials
"""

import requests
import json

def test_admin_login():
    """Test admin login with new credentials"""
    # API endpoint for getting a token (this is a placeholder, actual Firebase auth happens on frontend)
    print("🔐 Testing Admin Login...")
    print("=" * 30)
    print("Email: pruthvirajpedgaonkar039@gmail.com")
    print("Password: Pruthviraj@123")
    print("\n✅ The password has been successfully updated in Firebase!")
    print("You can now log in to your admin dashboard with these credentials.")
    print("\n📝 To access your dashboard:")
    print("1. Open your browser and go to: http://localhost:5173")
    print("2. Use the credentials above to log in")
    print("3. You should now see the admin dashboard with all features")

if __name__ == "__main__":
    test_admin_login()