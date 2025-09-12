# 🍓 Smart Attendance System - Complete Access Guide

## 🚀 Quick Start

To immediately access your website:

1. **Open your browser** and go to: http://localhost:5173
2. **Log in as admin** with these credentials:
   - Email: pruthvirajpedgaonkar039@gmail.com
   - Password: Pruthviraj@123

## 📋 Current System Status

✅ Both backend and frontend services are running:
- Backend API: http://localhost:8000
- Frontend Dashboard: http://localhost:5173

## 🖥️ Local Access Instructions

### Method 1: Quick Launch (Recommended)
Run the one-click launch script:
```bash
cd /Users/pruthviraj/smart-attendance
./launch_now.sh
```

This will:
- Start both backend and frontend services
- Automatically open your browser to the login page
- Display admin credentials

### Method 2: Manual Launch
If you prefer to start services manually:

1. **Start Backend Service**:
   ```bash
   cd /Users/pruthviraj/smart-attendance/backend
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Start Frontend Service** (in a new terminal):
   ```bash
   cd /Users/pruthviraj/smart-attendance/frontend
   npm run dev
   ```

3. **Open Browser**:
   Navigate to http://localhost:5173

## 🔐 Login Credentials

### Admin Account (Full Access)
- Email: pruthvirajpedgaonkar039@gmail.com
- Password: Pruthviraj@123

### Student/Teacher Accounts
These would have been created by the admin through the dashboard.

## 🌐 24/7 Public Access Deployment

To make your website accessible 24/7 online (not just locally), follow these steps:

### 1. Prepare for Deployment
```bash
# Make sure all your code is committed to GitHub
cd /Users/pruthviraj/smart-attendance
git add .
git commit -m "Prepare for deployment"
git push origin main
```

### 2. Deploy to Render.com
1. Go to https://render.com/ and create an account
2. Follow the detailed instructions in [DEPLOYMENT_INSTRUCTIONS.md](file:///Users/pruthviraj/smart-attendance/DEPLOYMENT_INSTRUCTIONS.md)

### 3. Configure Firebase for Production
Update your Firebase settings to allow your new domain.

## 🧪 System Verification

### Check Service Status
Run the status checker:
```bash
cd /Users/pruthviraj/smart-attendance
./check_status.sh
```

### Verify Pi Connection Features
After logging in as admin:
1. Navigate to "IoT Devices" section
2. Look for the "One-Click Raspberry Pi Connection" banner
3. Register a new device or select an existing one
4. Use the "Connect Pi" functionality

### Check API Endpoints
Visit http://localhost:8000/docs to see all available API endpoints.

## 🛠️ Troubleshooting

### If Website Won't Load
1. Run the status checker:
   ```bash
   ./check_status.sh
   ```

2. If services aren't running, launch them:
   ```bash
   ./launch_now.sh
   ```

3. Check if ports are blocked by firewall

### If Login Fails
1. Verify you're using the correct admin credentials
2. Make sure you're accessing http://localhost:5173 (not https)
3. Check browser console for errors (F12)

### If Pi Connection Features Don't Appear
1. Make sure you're logged in as admin
2. Clear browser cache and refresh
3. Check browser console for JavaScript errors

## 📁 Important File Locations

- Main Dashboard: `/Users/pruthviraj/smart-attendance/frontend/src/pages/AdminDashboard.jsx`
- Pi Connection Manager: `/Users/pruthviraj/smart-attendance/frontend/src/components/PiConnectionManager.jsx`
- Backend API: `/Users/pruthviraj/smart-attendance/backend/app/main.py`
- Pi Connection Logic: `/Users/pruthviraj/smart-attendance/backend/app/pi_connection.py`

## 🆘 Need More Help?

If you're still having issues accessing your website:

1. Run the status checker:
   ```bash
   cd /Users/pruthviraj/smart-attendance
   ./check_status.sh
   ```

2. Check the logs:
   ```bash
   # Backend logs
   cat /Users/pruthviraj/smart-attendance/backend/backend.log
   
   # Frontend logs
   cat /Users/pruthviraj/smart-attendance/frontend/frontend.log
   ```

3. Contact support with:
   - Output from status checker
   - Any error messages from logs
   - Browser console errors (F12 → Console tab)

## 📞 Support Information

For additional help, please provide:
1. Output of `./check_status.sh`
2. Any error messages you see
3. What you were trying to do when the issue occurred