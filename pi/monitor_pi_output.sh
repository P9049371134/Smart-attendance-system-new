#!/bin/bash

# 📊 Smart Attendance System - Pi Output Monitor
# This script helps you monitor your Raspberry Pi scanner output in real-time

PI_IP=""
PI_USER="pruthviraj"

echo "📊 Pi Output Monitor"
echo "==================="

# Get Pi IP from user
if [ $# -eq 0 ]; then
    echo "Please provide your Pi's IP address:"
    echo "Usage: ./monitor_pi_output.sh PI_IP_ADDRESS"
    echo "Example: ./monitor_pi_output.sh 100.64.1.23"
    exit 1
fi

PI_IP=$1

echo "Connecting to Pi: $PI_USER@$PI_IP"
echo "Press Ctrl+C to stop monitoring"
echo ""

# Function to check Pi scanner status
check_scanner_status() {
    echo "🔍 Checking scanner status..."
    ssh $PI_USER@$PI_IP "
        if pgrep -f 'pi_client_rfid.py' > /dev/null; then
            echo '✅ Scanner is RUNNING'
        else
            echo '❌ Scanner is NOT running'
            echo '   Start with: sudo python3 ~/smart-attendance/pi_client_rfid.py'
        fi
    "
    echo ""
}

# Function to show real-time logs
show_realtime_logs() {
    echo "📺 Real-time scanner output:"
    echo "----------------------------"
    
    # SSH and tail the scanner output
    ssh $PI_USER@$PI_IP "
        # Check if scanner is running
        if ! pgrep -f 'pi_client_rfid.py' > /dev/null; then
            echo '⚠️  Scanner not running. Starting in background...'
            cd ~/smart-attendance
            sudo python3 pi_client_rfid.py > scanner.log 2>&1 &
            sleep 3
        fi
        
        # Follow the log output
        if [ -f ~/smart-attendance/scanner.log ]; then
            tail -f ~/smart-attendance/scanner.log
        else
            echo 'Starting scanner and monitoring output...'
            cd ~/smart-attendance
            sudo python3 pi_client_rfid.py
        fi
    "
}

# Function to show current status
show_status() {
    echo "📊 Current Pi Status:"
    echo "--------------------"
    ssh $PI_USER@$PI_IP "
        echo 'System Info:'
        echo '  Hostname: \$(hostname)'
        echo '  IP: \$(hostname -I | awk '{print \$1}')'
        echo '  Uptime: \$(uptime -p)'
        echo ''
        
        echo 'Scanner Status:'
        if pgrep -f 'pi_client_rfid.py' > /dev/null; then
            echo '  Status: ✅ RUNNING'
            echo '  PID: \$(pgrep -f pi_client_rfid.py)'
        else
            echo '  Status: ❌ STOPPED'
        fi
        echo ''
        
        echo 'Network Status:'
        if ping -c 1 192.168.1.105 > /dev/null 2>&1; then
            echo '  Server connection: ✅ OK'
        else
            echo '  Server connection: ❌ FAILED'
        fi
        echo ''
        
        echo 'Hardware Status:'
        echo '  CPU Temp: \$(vcgencmd measure_temp | cut -d= -f2)'
        echo '  Memory: \$(free -h | awk '/^Mem/ {print \$3 \"/\" \$2}')'
        echo '  Disk: \$(df -h / | awk 'NR==2 {print \$3 \"/\" \$2 \" (\" \$5 \" used)\"}')'
    "
    echo ""
}

# Main menu
while true; do
    echo "Choose monitoring option:"
    echo "1) Check scanner status"
    echo "2) Show real-time logs"
    echo "3) Show system status"
    echo "4) Start scanner"
    echo "5) Stop scanner"
    echo "6) Exit"
    echo ""
    read -p "Enter choice [1-6]: " choice
    
    case $choice in
        1)
            check_scanner_status
            ;;
        2)
            show_realtime_logs
            ;;
        3)
            show_status
            ;;
        4)
            echo "🚀 Starting scanner..."
            ssh $PI_USER@$PI_IP "cd ~/smart-attendance && sudo python3 pi_client_rfid.py > scanner.log 2>&1 &"
            echo "✅ Scanner started in background"
            ;;
        5)
            echo "🛑 Stopping scanner..."
            ssh $PI_USER@$PI_IP "sudo pkill -f pi_client_rfid.py"
            echo "✅ Scanner stopped"
            ;;
        6)
            echo "👋 Goodbye!"
            exit 0
            ;;
        *)
            echo "❌ Invalid choice. Please try again."
            ;;
    esac
    
    echo ""
    read -p "Press Enter to continue..."
    echo ""
done