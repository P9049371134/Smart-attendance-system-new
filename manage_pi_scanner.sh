#!/bin/bash

# Management script for Pi scanner service
# This script allows you to control the Pi scanner service remotely

# Use your specific Pi details
PI_IP="100.73.20.56"
PI_USER="pruthviraj"

# If an argument is provided, use it as the command
COMMAND=${1:-status}

echo "🍓 Managing Smart Attendance Pi Scanner on $PI_USER@$PI_IP"
echo "========================================================="

case $COMMAND in
    "status")
        echo "🔍 Checking service status..."
        ssh $PI_USER@$PI_IP "sudo systemctl status pi_scanner.service --no-pager"
        ;;
    "start")
        echo "🚀 Starting service..."
        ssh $PI_USER@$PI_IP "sudo systemctl start pi_scanner.service"
        echo "✅ Service started"
        ;;
    "stop")
        echo "🛑 Stopping service..."
        ssh $PI_USER@$PI_IP "sudo systemctl stop pi_scanner.service"
        echo "✅ Service stopped"
        ;;
    "restart")
        echo "🔄 Restarting service..."
        ssh $PI_USER@$PI_IP "sudo systemctl restart pi_scanner.service"
        echo "✅ Service restarted"
        ;;
    "logs")
        echo "📋 Viewing logs (Ctrl+C to exit)..."
        ssh $PI_USER@$PI_IP "sudo journalctl -u pi_scanner.service -f"
        ;;
    "disable")
        echo "🚫 Disabling service..."
        ssh $PI_USER@$PI_IP "sudo systemctl disable pi_scanner.service"
        echo "✅ Service disabled"
        ;;
    "enable")
        echo "✅ Enabling service..."
        ssh $PI_USER@$PI_IP "sudo systemctl enable pi_scanner.service"
        echo "✅ Service enabled"
        ;;
    *)
        echo "❌ Unknown command: $COMMAND"
        echo "   Available commands: status, start, stop, restart, logs, disable, enable"
        exit 1
        ;;
esac