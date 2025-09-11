#!/bin/bash

echo "🔍 Finding IP Addresses for Smart Attendance Setup"
echo "=================================================="

echo ""
echo "📱 Your Mac's IP Addresses:"
echo "----------------------------"

# Check for Tailscale
if command -v tailscale &> /dev/null; then
    TAILSCALE_IP=$(tailscale ip -4 2>/dev/null)
    if [ -n "$TAILSCALE_IP" ]; then
        echo "✅ Tailscale IP: $TAILSCALE_IP"
        echo "   Use this in Pi config: BACKEND_URL = \"http://$TAILSCALE_IP:8000\""
    else
        echo "⚠️  Tailscale installed but not connected. Run: sudo tailscale up"
    fi
else
    echo "❌ Tailscale not installed. Install with: brew install tailscale"
fi

# Local network IP
LOCAL_IP=$(ifconfig | grep "inet " | grep -v 127.0.0.1 | head -1 | awk '{print $2}')
if [ -n "$LOCAL_IP" ]; then
    echo "🏠 Local Network IP: $LOCAL_IP"
    echo "   Use this in Pi config: BACKEND_URL = \"http://$LOCAL_IP:8000\""
fi

echo ""
echo "🍓 Finding Raspberry Pi on Network:"
echo "-----------------------------------"

if [ -n "$LOCAL_IP" ]; then
    NETWORK=$(echo $LOCAL_IP | cut -d. -f1-3)
    echo "Scanning network $NETWORK.0/24 for Raspberry Pi..."
    
    # Quick scan for Pi
    nmap -sn $NETWORK.0/24 2>/dev/null | grep -A 1 "Raspberry Pi" || \
    nmap -sn $NETWORK.0/24 2>/dev/null | grep "Nmap scan report" | grep -v "$LOCAL_IP"
fi

echo ""
echo "📋 Next Steps:"
echo "-------------"
echo "1. If using Tailscale:"
echo "   - Install on Mac: brew install tailscale"
echo "   - Connect: sudo tailscale up"
echo "   - Install on Pi: curl -fsSL https://tailscale.com/install.sh | sh"
echo "   - Connect Pi: sudo tailscale up"
echo ""
echo "2. Copy files to Pi:"
echo "   ./copy_to_pi.sh PI_IP_ADDRESS"
echo ""
echo "3. SSH to Pi:"
echo "   ssh pi@PI_IP_ADDRESS"
echo ""
echo "4. Update Pi config with your Mac's IP (shown above)"