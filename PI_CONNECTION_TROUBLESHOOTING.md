# Raspberry Pi Connection Features Tab Troubleshooting Guide

## Issue: Raspberry Pi Connection Features Tab Not Visible

If you're not seeing the "Raspberry Pi Connection Features" tab in your admin dashboard, follow these steps to troubleshoot:

## 1. Verify Implementation

First, let's make sure the code changes were properly implemented:

### Check AdminDashboard.jsx
File: `frontend/src/pages/AdminDashboard.jsx`

The tab should be visible in the navigation array:
```javascript
[
  { id: 'overview', name: 'Overview' },
  { id: 'users', name: 'Manage Users' },
  { id: 'student-management', name: 'Student Management' },
  { id: 'devices', name: 'IoT Devices' },
  { id: 'pi-connection', name: 'Raspberry Pi Connection Features' },  // This line should exist
  { id: 'student-devices', name: 'Student Devices' },
  { id: 'ai-analytics', name: 'AI Analytics' },
  { id: 'attendance', name: 'Attendance Logs' }
]
```

And the tab content should be rendered:
```javascript
{activeTab === 'pi-connection' && (
  <PiConnectionManager devices={devices} />
)}
```

### Check PiConnectionManager.jsx
File: `frontend/src/components/PiConnectionManager.jsx`

The component should have the updated title:
```javascript
<h3 className="text-xl font-bold text-purple-800">Raspberry Pi Connection Features</h3>
```

## 2. Restart Services Properly

Stop all running services and restart them cleanly:

### Stop services:
```bash
# Find and stop uvicorn (backend)
ps aux | grep uvicorn
kill -9 [PID]

# Find and stop vite (frontend)
ps aux | grep vite
kill -9 [PID]
```

### Start services:
```bash
# In backend directory
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# In frontend directory (new terminal)
cd frontend
npm run dev
```

Or use the provided troubleshooting script:
```bash
cd smart-attendance
python3 troubleshoot_pi_tab.py
```

## 3. Clear Browser Cache

Browser caching is a common cause of not seeing changes:

1. **Hard Refresh**: 
   - Chrome/Firefox: `Ctrl+Shift+R` (Windows) or `Cmd+Shift+R` (Mac)
   - Safari: `Cmd+Shift+R`

2. **Clear Cache Completely**:
   - Chrome: Settings → Privacy and security → Clear browsing data → Select "All time" and check "Cached images and files"
   - Firefox: Settings → Privacy & Security → Cookies and Site Data → Clear Data → Check "Cached Web Content"
   - Safari: Develop → Empty Caches (enable Develop menu in Preferences → Advanced)

3. **Use Incognito/Private Window**:
   - Chrome: `Ctrl+Shift+N` (Windows) or `Cmd+Shift+N` (Mac)
   - Firefox: `Ctrl+Shift+P` (Windows) or `Cmd+Shift+P` (Mac)
   - Safari: `Cmd+Shift+N`

## 4. Direct Navigation

Try navigating directly to the Pi Connection tab:
- URL: `http://localhost:5173/#pi-connection`

Or use the provided script:
```bash
cd smart-attendance
python3 open_pi_tab_direct.py
```

## 5. Check Browser Console for Errors

Open browser developer tools to check for JavaScript errors:
1. Press `F12` or `Ctrl+Shift+I` (Windows) or `Cmd+Option+I` (Mac)
2. Go to the "Console" tab
3. Look for any error messages when the page loads
4. Refresh the page and watch for new errors

## 6. Verify Backend Endpoints

Check if the Pi connection endpoints are properly registered:

Visit: `http://localhost:8000/docs`

Look for the "pi-connection" section with these endpoints:
- `POST /api/pi/connect`
- `GET /api/pi/status/{device_id}`
- `POST /api/pi/verify/{device_id}`
- `POST /api/pi/disconnect/{device_id}`

## 7. Check Network Requests

In browser developer tools:
1. Go to the "Network" tab
2. Refresh the page
3. Look for any failed requests (shown in red)
4. Check if the main page and JavaScript files are loading correctly

## 8. Try Different Browser

Sometimes browser-specific issues can cause problems:
- Try Chrome, Firefox, Safari, or Edge
- Make sure you're using a modern browser version

## 9. Verify File Changes

Double-check that the files were actually modified:

```bash
# Check AdminDashboard.jsx
cat frontend/src/pages/AdminDashboard.jsx | grep -A 5 -B 5 "pi-connection"

# Check PiConnectionManager.jsx
cat frontend/src/components/PiConnectionManager.jsx | grep -A 3 -B 3 "Raspberry Pi Connection Features"
```

## 10. Rebuild Frontend (if using build system)

If you're using a build system, try rebuilding:

```bash
cd frontend
npm run build
```

## 11. Check for Syntax Errors

Verify there are no syntax errors in the modified files:

```bash
# Check AdminDashboard.jsx
npx eslint frontend/src/pages/AdminDashboard.jsx

# Check PiConnectionManager.jsx
npx eslint frontend/src/components/PiConnectionManager.jsx
```

## 12. Manual Verification Steps

If none of the above works:

1. **Check file timestamps**:
   ```bash
   ls -la frontend/src/pages/AdminDashboard.jsx
   ls -la frontend/src/components/PiConnectionManager.jsx
   ```

2. **View file contents**:
   ```bash
   # Check that the tab exists in navigation
   grep -n "pi-connection" frontend/src/pages/AdminDashboard.jsx
   
   # Check that the component is imported
   grep -n "PiConnectionManager" frontend/src/pages/AdminDashboard.jsx
   
   # Check that the component is used
   grep -n "pi-connection.*PiConnectionManager" frontend/src/pages/AdminDashboard.jsx
   ```

3. **Check for any error messages in terminal**:
   Look at the output from your backend and frontend services for any error messages.

## Need More Help?

If you're still experiencing issues after following all these steps:

1. Take a screenshot of your admin dashboard showing the missing tab
2. Take a screenshot of your browser console with any error messages
3. Share the output of: `ps aux | grep -E "(uvicorn|vite)"`
4. Contact support with these details

## Quick Command Summary

```bash
# Stop services
ps aux | grep uvicorn | grep -v grep | awk '{print $2}' | xargs kill -9
ps aux | grep vite | grep -v grep | awk '{print $2}' | xargs kill -9

# Start services
cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
cd frontend && npm run dev &

# Open Pi Connection tab directly
python3 open_pi_tab_direct.py

# Run troubleshooting script
python3 troubleshoot_pi_tab.py
```