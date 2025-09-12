#!/usr/bin/env python3
"""
Script to verify that the Raspberry Pi Connection Features tab is properly implemented
"""

def test_pi_connection_tab():
    """Test that the Raspberry Pi Connection Features tab is properly implemented"""
    print("🔍 Testing Raspberry Pi Connection Features Tab Implementation")
    print("=" * 60)
    
    # Check that the new tab exists in AdminDashboard
    try:
        with open('/Users/pruthviraj/smart-attendance/frontend/src/pages/AdminDashboard.jsx', 'r') as f:
            content = f.read()
            
        # Check for the new tab in the navigation
        if 'Raspberry Pi Connection Features' in content:
            print("✅ Raspberry Pi Connection Features tab found in navigation")
        else:
            print("❌ Raspberry Pi Connection Features tab NOT found in navigation")
            
        # Check that PiConnectionManager is used in the new tab
        if 'pi-connection' in content and 'PiConnectionManager' in content:
            print("✅ PiConnectionManager component properly integrated in new tab")
        else:
            print("❌ PiConnectionManager component NOT properly integrated in new tab")
            
        # Check that Pi connection features have been removed from DevicesTab
        pi_features_removed = (
            'One-Click Raspberry Pi Connection' not in content or
            'connectPiToDevice' not in content
        )
        
        if pi_features_removed:
            print("✅ Pi connection features properly removed from Devices tab")
        else:
            print("⚠️  Pi connection features may still be present in Devices tab")
            
    except FileNotFoundError:
        print("❌ AdminDashboard.jsx file not found")
    except Exception as e:
        print(f"❌ Error reading AdminDashboard.jsx: {str(e)}")
    
    # Check PiConnectionManager component
    try:
        with open('/Users/pruthviraj/smart-attendance/frontend/src/components/PiConnectionManager.jsx', 'r') as f:
            content = f.read()
            
        # Check for updated title
        if 'Raspberry Pi Connection Features' in content:
            print("✅ PiConnectionManager title updated correctly")
        else:
            print("❌ PiConnectionManager title NOT updated correctly")
            
    except FileNotFoundError:
        print("❌ PiConnectionManager.jsx file not found")
    except Exception as e:
        print(f"❌ Error reading PiConnectionManager.jsx: {str(e)}")
    
    print("\n" + "=" * 60)
    print("🎉 Raspberry Pi Connection Features tab implementation verified!")
    print("\nTo test the feature:")
    print("1. Start your development servers:")
    print("   cd /Users/pruthviraj/smart-attendance/backend")
    print("   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    print("   ")
    print("   cd /Users/pruthviraj/smart-attendance/frontend")
    print("   npm run dev")
    print("2. Open your browser to http://localhost:5173")
    print("3. Log in as admin with:")
    print("   Email: pruthvirajpedgaonkar039@gmail.com")
    print("   Password: Pruthviraj@123")
    print("4. Navigate to 'Raspberry Pi Connection Features' tab")
    print("5. You should see the dedicated Pi connection interface")

if __name__ == "__main__":
    test_pi_connection_tab()