# Raspberry Pi Setup Guide
# Smart Hybrid Attendance System - Himanshu's Configuration

## Quick Setup Commands

### 1. Install System Packages
```bash
sudo apt update
sudo apt install -y python3-pip python3-dev
sudo apt install -y wireless-tools net-tools bluetooth bluez arp-scan
```

### 2. Install Python Dependencies
```bash
pip3 install requests --user
```

### 3. Optional: RFID Reader Setup (if you have MFRC522)
```bash
sudo apt install -y python3-rpi.gpio
pip3 install mfrc522 --user
```

### 4. Enable SSH (if needed)
```bash
sudo systemctl enable ssh
sudo systemctl start ssh
```

### 5. Install Tailscale
```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

### 6. Run the Scanner
```bash
cd ~/smart-attendance
sudo python3 pi_client_rfid_himanshu.py
```

## Configuration Details

- **Backend URL**: http://100.104.166.12:8000
- **Device ID**: PI_HIMANSHU_MAIN  
- **Classroom**: ROOM_A_101
- **API Key**: himanshu-pi-2024

## Troubleshooting

### WiFi Scanning Issues
```bash
# Check WiFi interface
iwconfig

# Test arp-scan
sudo arp-scan -l

# Check wireless tools
sudo iwlist wlan0 scan
```

### Bluetooth Issues
```bash
# Check Bluetooth status
sudo hciconfig -a

# Enable Bluetooth
sudo hciconfig hci0 up

# Test scan
sudo hcitool scan
```

### Connection Issues
```bash
# Test backend connection
curl http://100.104.166.12:8000/

# Check Tailscale
tailscale status
```

## File Structure
```
~/smart-attendance/
├── pi_client_rfid_himanshu.py  # Main scanner
├── requirements.txt             # Python dependencies  
├── pi_connection_config.json   # Configuration
└── setup_guide.md              # This file
```