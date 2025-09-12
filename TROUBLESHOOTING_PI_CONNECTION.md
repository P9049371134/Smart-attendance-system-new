# 🍓 Raspberry Pi Connection Feature - Troubleshooting Guide

This guide will help you verify that the Raspberry Pi connection features are properly visible and working in your Smart Attendance System.

## ✅ Services Status Check

First, let's verify that both services are running:

```bash
# Check if backend (uvicorn) is running
ps aux | grep uvicorn

# Check if frontend (vite) is running  
ps aux | grep vite
```

You should see processes similar to:
- `python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
- `node .../vite`

## 🔧 If Services Aren't Running

If the services aren't running, start them:

```bash
# Terminal 1: Start backend
cd /Users/pruthviraj/smart-attendance/backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Start frontend
cd /Users/pruthviraj/smart-attendance/frontend
npm run dev
```

## 🌐 Browser Verification Steps

1. **Open your browser** and navigate to: http://localhost:5173

2. **Log in as an admin user**:
   - If you don't have admin credentials, check your Firebase authentication setup
   - Admin users will see additional tabs in the dashboard

3. **Navigate to the "IoT Devices" section**:
   - After logging in, you should see a navigation bar with multiple tabs
   - Click on "IoT Devices"

4. **Look for these specific elements**:

   ### 🍓 One-Click Raspberry Pi Connection Banner
   - At the top of the Devices tab, you should see a purple banner with:
     - Title: "One-Click Raspberry Pi Connection"
     - Text: "Connect your Pi to any device with a single click"
     - Buttons for quick connection to your devices

   ### 📋 Device Registration Form
   - Scroll down to find the "Register New IoT Device" form
   - After registering a new device, you should see:
     - An input field for "Pi IP Address"
     - A button labeled "Connect Pi to New Device"

   ### 🔌 Individual Device Actions
   - In the devices table, each device should have action buttons:
     - "🔌 Connect Pi" button
     - "Check Status" button
     - "Verify Connection" button

## 🔍 If You Still Don't See the Changes

1. **Clear browser cache**:
   - Hard refresh: Ctrl+F5 (Windows/Linux) or Cmd+Shift+R (Mac)
   - Or open an incognito/private browsing window

2. **Check browser console for errors**:
   - Press F12 to open developer tools
   - Go to the Console tab
   - Look for any error messages when loading the page

3. **Verify you're logged in as admin**:
   - The Pi connection features are only visible to admin users
   - If you're logged in as a student or teacher, you won't see these features

4. **Check network requests**:
   - In developer tools, go to the Network tab
   - Refresh the page
   - Look for requests to:
     - `http://localhost:8000/api/pi/*` (should show 401 if not authenticated)
     - Any failed requests in red

## 🧪 Backend API Verification

You can also verify the backend endpoints directly:

```bash
# Check if Pi endpoints exist
curl -s http://localhost:8000/openapi.json | grep -A 2 -B 2 "pi"

# Test Pi connection endpoint (should return 401 without auth)
curl -s -w "%{http_code}" -o /dev/null -X POST \
  -H "Content-Type: application/json" \
  -d '{"device_id":"test","pi_ip":"100.73.20.56"}' \
  http://localhost:8000/api/pi/connect
```

## 📁 File Verification

Verify that the correct files have been modified:

```bash
# Check AdminDashboard.jsx
grep -n "One-Click Raspberry Pi\|Connect Pi to New Device" \
  /Users/pruthviraj/smart-attendance/frontend/src/pages/AdminDashboard.jsx

# Check PiConnectionManager.jsx
grep -n "Raspberry Pi Connection Manager\|Connect & Verify Pi" \
  /Users/pruthviraj/smart-attendance/frontend/src/components/PiConnectionManager.jsx
```

## 🆘 Still Having Issues?

If you're still not seeing the changes:

1. Double-check that you're accessing the right URL: http://localhost:5173
2. Make sure you're logged in as an admin user
3. Try restarting both services:
   ```bash
   # Stop services
   pkill -f "uvicorn app.main:app"
   pkill -f "vite"
   
   # Start services again
   # (Run the start commands from above)
   ```
4. Check if there are any error messages in the terminal where you started the services

## 📞 Need More Help?

If you're still experiencing issues, please share:
1. Any error messages from the browser console
2. Any error messages from the backend or frontend terminals
3. A screenshot of what you're seeing in the browser
4. Confirmation that you're logged in as an admin user

This will help us troubleshoot further.