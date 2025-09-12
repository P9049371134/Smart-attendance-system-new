#!/bin/bash

# Smart Attendance System - Quick Launch Script
# This script starts both backend and frontend services

echo "🚀 Smart Attendance System - Quick Launch"
echo "=========================================="

# Function to check if a port is in use
check_port() {
  if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1; then
    return 0
  else
    return 1
  fi
}

# Function to kill processes on a port
kill_port() {
  if check_port $1; then
    echo "⚠️  Killing existing process on port $1..."
    lsof -ti:$1 | xargs kill -9 2>/dev/null || true
    sleep 2
  fi
}

# Detect OS and set open command
if [[ "$OSTYPE" == "darwin"* ]]; then
  OPEN_CMD="open"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
  OPEN_CMD="xdg-open"
else
  OPEN_CMD="echo"
fi

echo "Checking for existing processes..."
kill_port 8000
kill_port 5173

# Start backend service
echo "Starting backend service..."
cd /Users/pruthviraj/smart-attendance/backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > backend.log 2>&1 &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start frontend service
echo "Starting frontend service..."
cd /Users/pruthviraj/smart-attendance/frontend
npm run dev > frontend.log 2>&1 &
FRONTEND_PID=$!

# Wait for services to initialize
echo "Waiting for services to initialize..."
sleep 5

# Check if services started successfully
if check_port 8000; then
  echo "✅ Backend service started successfully on port 8000"
else
  echo "❌ Failed to start backend service"
  echo "Check backend.log for details"
fi

if check_port 5173; then
  echo "✅ Frontend service started successfully on port 5173"
  
  # Open browser
  echo "Opening browser..."
  $OPEN_CMD http://localhost:5173 2>/dev/null || echo "Please open your browser to http://localhost:5173"
else
  echo "❌ Failed to start frontend service"
  echo "Check frontend.log for details"
fi

echo ""
echo "📝 Admin Login Credentials:"
echo "   Email: pruthvirajpedgaonkar039@gmail.com"
echo "   Password: Pruthviraj@123"
echo ""
echo "💡 To stop the services, press Ctrl+C or run 'pkill -f uvicorn && pkill -f vite'"
echo "📊 Backend API docs available at: http://localhost:8000/docs"