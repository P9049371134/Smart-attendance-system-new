#!/bin/bash

# Management script for Pi RFID scanner service
# This script allows you to control the RFID scanner service remotely

echo "🍓 Smart Attendance Pi RFID Scanner Management"
echo "=============================================="

# Use your specific Pi details
PI_IP="100.73.20.56"
PI_USER="pruthviraj"

echo "📍 Target Pi: $PI_USER@$PI_IP"
echo ""

# Check if action parameter is provided
if [ $# -eq 0 ]; then
    echo "Usage: $0 [start|stop|restart|status|logs|test]"
    echo ""
    echo "Commands:"
    echo "  start   - Start the RFID scanner service"
    echo "  stop    - Stop the RFID scanner service"
    echo "  restart - Restart the RFID scanner service"
    echo "  status  - Check the service status"
    echo "  logs    - View real-time logs"
    echo "  test    - Run a single test scan"
    echo ""
    exit 1
fi

ACTION=$1

case $ACTION in
    start)
        echo "🚀 Starting Pi RFID scanner service..."
        ssh $PI_USER@$PI_IP "sudo systemctl start pi_rfid_scanner.service"
        ssh $PI_USER@$PI_IP "sudo systemctl status pi_rfid_scanner.service --no-pager -l"
        ;;
    stop)
        echo "🛑 Stopping Pi RFID scanner service..."
        ssh $PI_USER@$PI_IP "sudo systemctl stop pi_rfid_scanner.service"
        ssh $PI_USER@$PI_IP "sudo systemctl status pi_rfid_scanner.service --no-pager -l"
        ;;
    restart)
        echo "🔄 Restarting Pi RFID scanner service..."
        ssh $PI_USER@$PI_IP "sudo systemctl restart pi_rfid_scanner.service"
        ssh $PI_USER@$PI_IP "sudo systemctl status pi_rfid_scanner.service --no-pager -l"
        ;;
    status)
        echo "🔍 Checking Pi RFID scanner service status..."
        ssh $PI_USER@$PI_IP "sudo systemctl status pi_rfid_scanner.service --no-pager -l"
        ;;
    logs)
        echo "📋 Viewing Pi RFID scanner logs (Ctrl+C to exit)..."
        ssh $PI_USER@$PI_IP "sudo journalctl -u pi_rfid_scanner.service -f"
        ;;
    test)
        echo "🧪 Running single test scan..."
        ssh $PI_USER@$PI_IP "cd /home/pruthviraj && python3 pi_client_rfid.py --test"
        ;;
    *)
        echo "❌ Unknown command: $ACTION"
        echo "Usage: $0 [start|stop|restart|status|logs|test]"
        exit 1
        ;;
esac