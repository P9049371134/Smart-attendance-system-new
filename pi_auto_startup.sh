#!/bin/bash

# Smart Attendance Auto-Startup Script
# This script automatically starts the attendance scanner on boot
# No manual intervention required!

echo "🤖 Smart Attendance Auto-Startup System"
echo "======================================="

# Configuration - AUTO-DETECTED
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/pi_client_rfid.py"
LOG_FILE="$SCRIPT_DIR/attendance_auto.log"
PID_FILE="$SCRIPT_DIR/attendance.pid"

# Auto-detect website URL (will be updated during deployment)
WEBSITE_URL="https://smart-attendance-system.onrender.com"

# Function to log with timestamp
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# Function to check internet connection
check_internet() {
    log_message "🌐 Checking internet connection..."
    if ping -c 1 google.com &> /dev/null; then
        log_message "✅ Internet connection available"
        return 0
    else
        log_message "❌ No internet connection, retrying in 30 seconds..."
        return 1
    fi
}

# Function to check if website is reachable
check_website() {
    log_message "🔗 Checking website connectivity: $WEBSITE_URL"
    if curl -s --connect-timeout 10 "$WEBSITE_URL" > /dev/null; then
        log_message "✅ Website is reachable"
        return 0
    else
        log_message "❌ Website not reachable, retrying in 30 seconds..."
        return 1
    fi
}

# Function to start the scanner
start_scanner() {
    log_message "🚀 Starting Smart Attendance Scanner..."
    
    # Kill any existing process
    if [ -f "$PID_FILE" ]; then
        OLD_PID=$(cat "$PID_FILE")
        if ps -p "$OLD_PID" > /dev/null 2>&1; then
            log_message "🛑 Stopping existing scanner (PID: $OLD_PID)"
            kill "$OLD_PID"
            sleep 2
        fi
        rm -f "$PID_FILE"
    fi
    
    # Start new scanner process
    cd "$SCRIPT_DIR"
    nohup sudo python3 "$PYTHON_SCRIPT" >> "$LOG_FILE" 2>&1 &
    NEW_PID=$!
    echo "$NEW_PID" > "$PID_FILE"
    
    log_message "✅ Scanner started with PID: $NEW_PID"
    log_message "📊 Connecting to website: $WEBSITE_URL"
    log_message "📝 Logs are being written to: $LOG_FILE"
}

# Function to monitor scanner health
monitor_scanner() {
    while true; do
        if [ -f "$PID_FILE" ]; then
            PID=$(cat "$PID_FILE")
            if ps -p "$PID" > /dev/null 2>&1; then
                # Scanner is running, check if it's responsive
                sleep 60  # Check every minute
            else
                log_message "⚠️ Scanner process died, restarting..."
                start_scanner
                sleep 10
            fi
        else
            log_message "⚠️ PID file missing, restarting scanner..."
            start_scanner
            sleep 10
        fi
    done
}

# Main execution
main() {
    log_message "🤖 Smart Attendance Auto-Startup initiated"
    log_message "📍 Working directory: $SCRIPT_DIR"
    
    # Wait for system to fully boot
    log_message "⏳ Waiting 30 seconds for system to fully boot..."
    sleep 30
    
    # Wait for internet connection
    while ! check_internet; do
        sleep 30
    done
    
    # Wait for website to be available
    while ! check_website; do
        sleep 30
    done
    
    # Start the scanner
    start_scanner
    
    # Monitor and restart if needed
    log_message "👁️ Starting health monitoring (auto-restart if needed)"
    monitor_scanner
}

# Handle script termination
cleanup() {
    log_message "🛑 Auto-startup script terminated"
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            log_message "🛑 Stopping scanner (PID: $PID)"
            kill "$PID"
        fi
        rm -f "$PID_FILE"
    fi
    exit 0
}

trap cleanup SIGINT SIGTERM

# Check if we're running as root (required for scanning)
if [ "$EUID" -ne 0 ]; then
    log_message "❌ This script must run as root (for device scanning)"
    log_message "💡 The systemd service will handle this automatically"
    exit 1
fi

# Start the main process
main