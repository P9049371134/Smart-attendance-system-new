# Smart Attendance System - Raspberry Pi Configuration
# Update these values for your setup

# Backend Configuration
BACKEND_URL = "http://YOUR_MAC_TAILSCALE_IP:8000"  # Replace with your Mac's Tailscale IP
# Example: "http://100.64.1.23:8000"

# Device Configuration
DEVICE_ID = "PI_CLASSROOM_01"        # Unique identifier for this Pi
CLASSROOM_ID = "ROOM_A_101"          # Classroom this Pi monitors
API_KEY = "your_device_api_key_here" # Get from admin dashboard

# Scanning Configuration
SCAN_INTERVAL = 10    # seconds between scans
WIFI_INTERFACE = "wlan0"  # WiFi interface name

# Hardware Configuration
# RFID RC522 wiring (for reference):
# VCC  → Pin 1  (3.3V)
# RST  → Pin 22 (GPIO 25)  
# GND  → Pin 6  (GND)
# MISO → Pin 21 (GPIO 9)
# MOSI → Pin 19 (GPIO 10)
# SCK  → Pin 23 (GPIO 11)
# SDA  → Pin 24 (GPIO 8)

# Network Notes:
# - This Pi uses Tailscale for secure remote access
# - Username: pruthviraj
# - Make sure both Pi and server are connected to Tailscale