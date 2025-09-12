#!/bin/bash

echo "🍓 Smart Attendance System - Pi Connection Verification"
echo "======================================================"
echo ""

# Check if required services are running
echo "🔍 Checking if required services are running..."
echo ""

# Check backend
if pgrep -f "uvicorn app.main:app" > /dev/null; then
    echo "✅ Backend service (uvicorn) is running"
    BACKEND_STATUS="RUNNING"
else
    echo "❌ Backend service (uvicorn) is NOT running"
    BACKEND_STATUS="STOPPED"
fi

# Check frontend
if pgrep -f "vite" > /dev/null; then
    echo "✅ Frontend service (vite) is running"
    FRONTEND_STATUS="RUNNING"
else
    echo "❌ Frontend service (vite) is NOT running"
    FRONTEND_STATUS="STOPPED"
fi

echo ""
echo "🔍 Checking backend Pi endpoints..."
echo ""

# Test backend endpoints
if [ "$BACKEND_STATUS" = "RUNNING" ]; then
    # Check if Pi endpoints exist in OpenAPI spec
    PI_ENDPOINTS=$(curl -s http://localhost:8000/openapi.json | grep -o "/api/pi/[^\"]*" | wc -l)
    
    if [ "$PI_ENDPOINTS" -gt 0 ]; then
        echo "✅ Pi connection endpoints are registered in the backend"
        echo "   Found $PI_ENDPOINTS Pi-related endpoints"
    else
        echo "❌ No Pi connection endpoints found in backend"
    fi
    
    # Test authentication requirement
    AUTH_TEST=$(curl -s -w "%{http_code}" -o /dev/null -X POST \
        -H "Content-Type: application/json" \
        -d '{"device_id":"test","pi_ip":"100.73.20.56"}' \
        http://localhost:8000/api/pi/connect)
    
    if [ "$AUTH_TEST" = "401" ]; then
        echo "✅ Pi connection correctly requires authentication"
    else
        echo "⚠️ Pi connection authentication check returned status: $AUTH_TEST"
    fi
else
    echo "⚠️ Cannot check backend endpoints - service not running"
fi

echo ""
echo "🔍 Checking frontend components..."
echo ""

# Test frontend accessibility
if [ "$FRONTEND_STATUS" = "RUNNING" ]; then
    FRONTEND_ACCESS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5173)
    
    if [ "$FRONTEND_ACCESS" = "200" ]; then
        echo "✅ Frontend is accessible at http://localhost:5173"
    else
        echo "❌ Frontend returned status code: $FRONTEND_ACCESS"
    fi
else
    echo "⚠️ Cannot check frontend - service not running"
fi

echo ""
echo "🔍 Checking file modifications..."
echo ""

# Check if key files have been modified
ADMIN_DASHBOARD="/Users/pruthviraj/smart-attendance/frontend/src/pages/AdminDashboard.jsx"
PI_MANAGER="/Users/pruthviraj/smart-attendance/frontend/src/components/PiConnectionManager.jsx"

if [ -f "$ADMIN_DASHBOARD" ]; then
    if grep -q "One-Click Raspberry Pi Connection" "$ADMIN_DASHBOARD"; then
        echo "✅ AdminDashboard.jsx contains Pi connection banner"
    else
        echo "❌ AdminDashboard.jsx may be missing Pi connection banner"
    fi
    
    if grep -q "Connect Pi to New Device" "$ADMIN_DASHBOARD"; then
        echo "✅ AdminDashboard.jsx contains 'Connect Pi to New Device' button"
    else
        echo "❌ AdminDashboard.jsx may be missing 'Connect Pi to New Device' button"
    fi
else
    echo "❌ AdminDashboard.jsx file not found"
fi

if [ -f "$PI_MANAGER" ]; then
    if grep -q "Raspberry Pi Connection Manager" "$PI_MANAGER"; then
        echo "✅ PiConnectionManager.jsx contains Pi connection manager"
    else
        echo "❌ PiConnectionManager.jsx may be missing Pi connection manager"
    fi
else
    echo "❌ PiConnectionManager.jsx file not found"
fi

echo ""
echo "📋 Summary"
echo "========="
echo ""

if [ "$BACKEND_STATUS" = "RUNNING" ] && [ "$FRONTEND_STATUS" = "RUNNING" ]; then
    echo "✅ Both services are running"
    echo ""
    echo "📝 Next steps:"
    echo "1. Open your browser and navigate to http://localhost:5173"
    echo "2. Log in as an admin user"
    echo "3. Navigate to the 'IoT Devices' section"
    echo "4. Look for the 'One-Click Raspberry Pi Connection' banner"
    echo "5. Check the device registration form for the 'Connect Pi to New Device' button"
else
    echo "⚠️ Some services are not running"
    echo ""
    echo "🔧 To start services:"
    echo "   Terminal 1: cd /Users/pruthviraj/smart-attendance/backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
    echo "   Terminal 2: cd /Users/pruthviraj/smart-attendance/frontend && npm run dev"
fi

echo ""
echo "📖 For detailed troubleshooting, check the TROUBLESHOOTING_PI_CONNECTION.md file"