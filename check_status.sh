#!/bin/bash

# Smart Attendance System - Status Checker
# This script checks if the backend and frontend services are running

echo "🍓 Smart Attendance System - Status Check"
echo "========================================="

# Function to check if a port is in use
check_port() {
  if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1; then
    return 0
  else
    return 1
  fi
}

# Check backend service
echo "🔍 Checking backend service (port 8000)..."
if check_port 8000; then
  echo "✅ Backend service is running"
  BACKEND_STATUS="RUNNING"
else
  echo "❌ Backend service is NOT running"
  BACKEND_STATUS="STOPPED"
fi

# Check frontend service
echo "🔍 Checking frontend service (port 5173)..."
if check_port 5173; then
  echo "✅ Frontend service is running"
  FRONTEND_STATUS="RUNNING"
else
  echo "❌ Frontend service is NOT running"
  FRONTEND_STATUS="STOPPED"
fi

echo ""
echo "📋 Summary:"
echo "==========="

if [ "$BACKEND_STATUS" = "RUNNING" ] && [ "$FRONTEND_STATUS" = "RUNNING" ]; then
  echo "🎉 All services are running!"
  echo ""
  echo "🌐 Access your website at: http://localhost:5173"
  echo "📚 Backend API docs: http://localhost:8000/docs"
  echo ""
  echo "🔐 Admin Login:"
  echo "   Email: pruthvirajpedgaonkar039@gmail.com"
  echo "   Password: Pruthviraj@123"
elif [ "$BACKEND_STATUS" = "RUNNING" ]; then
  echo "⚠️  Backend is running but frontend is not"
  echo "   Try starting the frontend with: cd /Users/pruthviraj/smart-attendance/frontend && npm run dev"
elif [ "$FRONTEND_STATUS" = "RUNNING" ]; then
  echo "⚠️  Frontend is running but backend is not"
  echo "   Try starting the backend with: cd /Users/pruthviraj/smart-attendance/backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
else
  echo "❌ Neither service is running"
  echo "   Start both services with: /Users/pruthviraj/smart-attendance/launch_now.sh"
fi