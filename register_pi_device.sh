#!/bin/bash

# Raspberry Pi Device Registration Helper
# This script helps register real Raspberry Pi devices using Tailscale IP addresses

echo "🍓 Raspberry Pi Device Registration Helper"
echo "========================================"

# Function to check if a port is in use
check_port() {
  if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1; then
    return 0
  else
    return 1
  fi
}

# Check if services are running
echo "🔍 Checking if required services are running..."
if ! check_port 8000; then
  echo "❌ Backend service is not running on port 8000"
  echo "Please start the backend service first:"
  echo "cd /Users/pruthviraj/smart-attendance/backend"
  echo "python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
  exit 1
fi

if ! check_port 5173; then
  echo "❌ Frontend service is not running on port 5173"
  echo "Please start the frontend service first:"
  echo "cd /Users/pruthviraj/smart-attendance/frontend"
  echo "npm run dev"
  exit 1
fi

echo "✅ Both services are running"

# Get device information
echo ""
echo "📝 Please provide the following information:"
echo ""

read -p "Device Name (e.g., 'Classroom A Pi'): " device_name
read -p "Classroom ID (e.g., 'ROOM_A_101'): " classroom_id
read -p "Classroom Name (e.g., 'Room A-101'): " classroom_name
read -p "Location (e.g., 'Building A, Floor 1'): " location
read -p "Pi Tailscale IP Address (e.g., 100.73.20.56): " pi_ip

# Validate IP address format
if ! [[ $pi_ip =~ ^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}$ ]]; then
  echo "❌ Invalid IP address format"
  exit 1
fi

echo ""
echo "📋 Device Information Summary:"
echo "============================"
echo "Device Name: $device_name"
echo "Classroom ID: $classroom_id"
echo "Classroom Name: $classroom_name"
echo "Location: $location"
echo "Pi IP: $pi_ip"
echo ""

read -p "Register this device? (y/N): " confirm
if [[ ! $confirm =~ ^[Yy]$ ]]; then
  echo "❌ Device registration cancelled"
  exit 0
fi

# Instructions for manual registration
echo ""
echo "📋 To register this device:"
echo "=========================="
echo "1. Open your browser and go to: http://localhost:5173"
echo "2. Log in as admin with:"
echo "   Email: pruthvirajpedgaonkar039@gmail.com"
echo "   Password: Pruthviraj@123"
echo "3. Navigate to 'IoT Devices' section"
echo "4. Fill in the device registration form with:"
echo "   Device Name: $device_name"
echo "   Classroom ID: $classroom_id"
echo "   Classroom Name: $classroom_name"
echo "   Location: $location"
echo "5. Click 'Register Device'"
echo "6. After registration, enter Pi IP ($pi_ip) in the 'Connect Pi to New Device' section"
echo "7. Click 'Connect Pi to New Device'"

echo ""
echo "💡 Pro Tip:"
echo "After connecting, you can verify the connection by:"
echo "1. Going to the device table"
echo "2. Finding your device"
echo "3. Clicking 'Check Status' or 'Verify Connection'"