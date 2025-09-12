import requests
import json

def test_pi_connection_features():
    """Test script to verify Pi connection features are working"""
    
    print("🍓 Testing Pi Connection Features")
    print("=" * 40)
    
    # Test 1: Check if we can access the main page
    try:
        response = requests.get('http://localhost:5173')
        if response.status_code == 200:
            print("✅ Frontend is accessible")
        else:
            print(f"❌ Frontend returned status code: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing frontend: {e}")
    
    # Test 2: Check if Pi endpoints exist in backend
    try:
        response = requests.get('http://localhost:8000/openapi.json')
        if response.status_code == 200:
            data = response.json()
            pi_endpoints = [path for path in data['paths'].keys() if '/pi/' in path]
            if pi_endpoints:
                print(f"✅ Found {len(pi_endpoints)} Pi endpoints:")
                for endpoint in pi_endpoints:
                    print(f"   {endpoint}")
            else:
                print("❌ No Pi endpoints found")
        else:
            print(f"❌ Error accessing OpenAPI spec: {response.status_code}")
    except Exception as e:
        print(f"❌ Error checking backend endpoints: {e}")
    
    # Test 3: Test Pi connection endpoint (should require auth)
    try:
        test_data = {
            "device_id": "test_device",
            "pi_ip": "100.73.20.56"
        }
        response = requests.post(
            'http://localhost:8000/api/pi/connect',
            json=test_data
        )
        if response.status_code == 401:
            print("✅ Pi connection correctly requires authentication")
        else:
            print(f"⚠️ Unexpected response from Pi connection: {response.status_code}")
            print(f"   Response: {response.text[:100]}...")
    except Exception as e:
        print(f"❌ Error testing Pi connection: {e}")
    
    print("\n📝 Next steps:")
    print("1. Open your browser and navigate to http://localhost:5173")
    print("2. Log in as admin with:")
    print("   Email: pruthvirajpedgaonkar039@gmail.com")
    print("   Password: Pruthviraj@123")
    print("3. Navigate to the 'IoT Devices' section")
    print("4. Look for the 'One-Click Raspberry Pi Connection' banner")
    print("5. Check the device registration form for the 'Connect Pi to New Device' button")

if __name__ == "__main__":
    test_pi_connection_features()