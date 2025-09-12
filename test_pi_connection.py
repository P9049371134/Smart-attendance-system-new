import json
import urllib.request
import urllib.parse
from urllib.error import URLError, HTTPError

def make_request(url, method='GET', data=None):
    """Make an HTTP request and return the response"""
    if isinstance(data, dict):
        data = json.dumps(data).encode('utf-8')
    
    req = urllib.request.Request(url, data=data)
    req.add_header('Content-Type', 'application/json')
    
    if method != 'GET':
        req.method = method
    
    try:
        with urllib.request.urlopen(req) as response:
            response_data = response.read().decode('utf-8')
            return {
                'status_code': response.getcode(),
                'data': response_data,
                'headers': dict(response.headers)
            }
    except HTTPError as e:
        return {
            'status_code': e.code,
            'data': e.read().decode('utf-8'),
            'headers': dict(e.headers)
        }
    except URLError as e:
        raise Exception(f"URL Error: {e.reason}")

def test_pi_endpoints():
    """Test Pi connection backend endpoints"""
    print("🔍 Testing Pi connection endpoints...\n")
    
    # Test 1: Check if Pi endpoints are in the OpenAPI spec
    try:
        openapi_response = make_request('http://localhost:8000/openapi.json')
        openapi_data = json.loads(openapi_response['data'])
        
        pi_paths = [path for path in openapi_data['paths'].keys() if '/pi/' in path]
        
        if pi_paths:
            print("✅ Pi connection endpoints found:")
            for path in pi_paths:
                print(f"   {path}")
        else:
            print("❌ No Pi connection endpoints found in OpenAPI spec")
            return
    except Exception as e:
        print(f"❌ Error accessing OpenAPI spec: {e}")
        return
    
    # Test 2: Test Pi connection without authentication (should fail)
    print("\n🔍 Testing Pi connection without authentication...")
    test_connection_data = {
        "device_id": "test_device",
        "pi_ip": "100.73.20.56"
    }
    
    try:
        connection_response = make_request('http://localhost:8000/api/pi/connect', 'POST', test_connection_data)
        
        if connection_response['status_code'] == 401 or 'No authorization' in connection_response['data']:
            print("✅ Pi connection correctly requires authentication")
        else:
            print("⚠️ Pi connection may not be properly secured")
            print(f"   Status code: {connection_response['status_code']}")
            print(f"   Response: {connection_response['data'][:100]}...")
    except Exception as e:
        print(f"❌ Error testing Pi connection: {e}")
    
    print("\n🎉 Pi connection functionality test completed!")
    print("\n📝 To test with authentication, you would need to:")
    print("   1. Obtain a valid authentication token from the login endpoint")
    print("   2. Include it in the Authorization header as \"Bearer <token>\"")

if __name__ == "__main__":
    test_pi_endpoints()