# 🍓 Raspberry Pi 4 Setup Guide for Smart Attendance System

## 📋 Requirements

### Hardware
- Raspberry Pi 4 (2GB RAM minimum)
- MicroSD card (16GB+)
- RFID RC522 Reader Module
- Jumper wires (Female-to-Female)
- Power supply for Pi
- Internet connection (WiFi or Ethernet)

### Software
- Raspberry Pi OS (Bullseye or newer)
- Python 3.7+

## 🔧 Step 1: Raspberry Pi OS Setup

1. **Flash Raspberry Pi OS**:
   - Download [Raspberry Pi Imager](https://www.raspberrypi.org/software/)
   - Flash Raspberry Pi OS to SD card
   - Enable SSH and WiFi during setup

2. **Boot and Update**:
   ```bash
   sudo apt update && sudo apt upgrade -y
   sudo reboot
   ```

## 🔌 Step 2: RFID RC522 Wiring

Connect your RC522 RFID reader to Raspberry Pi 4:

```
RC522 Pin  →  Pi 4 Pin  →  GPIO
VCC        →  Pin 1     →  3.3V
RST        →  Pin 22    →  GPIO 25
GND        →  Pin 6     →  GND
MISO       →  Pin 21    →  GPIO 9
MOSI       →  Pin 19    →  GPIO 10
SCK        →  Pin 23    →  GPIO 11
SDA        →  Pin 24    →  GPIO 8
```

### Visual Wiring Diagram:
```
RC522 Module    Raspberry Pi 4
┌─────────────┐ ┌─────────────────┐
│ VCC   •     │ │  3.3V • Pin 1   │
│ RST   •     │ │ Pin 22 • GPIO25 │
│ GND   •     │ │ Pin 6  • GND    │
│ MISO  •     │ │ Pin 21 • GPIO9  │
│ MOSI  •     │ │ Pin 19 • GPIO10 │
│ SCK   •     │ │ Pin 23 • GPIO11 │
│ SDA   •     │ │ Pin 24 • GPIO8  │
└─────────────┘ └─────────────────┘
```

## ⚙️ Step 3: Enable SPI Interface

1. **Enable SPI**:
   ```bash
   sudo raspi-config
   ```
   - Navigate to: `Interface Options` → `SPI` → `Yes`
   - Reboot: `sudo reboot`

2. **Verify SPI is enabled**:
   ```bash
   lsmod | grep spi
   # Should show: spi_bcm2835
   ```

## 📦 Step 4: Install Dependencies

1. **Update package lists**:
   ```bash
   sudo apt update
   ```

2. **Install Python packages**:
   ```bash
   sudo apt install python3-pip python3-dev -y
   sudo pip3 install RPi.GPIO
   sudo pip3 install mfrc522
   sudo pip3 install requests
   ```

3. **Install system tools for WiFi/Bluetooth scanning**:
   ```bash
   sudo apt install wireless-tools bluez bluez-tools -y
   ```

## 📁 Step 5: Setup Project Files

1. **Create project directory**:
   ```bash
   mkdir ~/smart-attendance
   cd ~/smart-attendance
   ```

2. **Copy the Python client** (copy the content from your computer):
   ```bash
   nano pi_client_rfid.py
   # Paste the Python code and save (Ctrl+X, Y, Enter)
   ```

3. **Make executable**:
   ```bash
   chmod +x pi_client_rfid.py
   ```

## 🌐 Step 6: Configuration

1. **Find your server IP**:
   - On your main computer, find your IP address:
     - Mac: `ifconfig | grep inet`
     - Windows: `ipconfig`
     - Linux: `ip addr show`

2. **Update configuration** in `pi_client_rfid.py`:
   ```python
   # Update these lines:
   BACKEND_URL = "http://192.168.1.100:8000"  # Your computer's IP
   DEVICE_ID = "PI_CLASSROOM_01"              # Unique device name
   CLASSROOM_ID = "ROOM_A_101"                # Your classroom
   API_KEY = "your_api_key_here"              # From admin dashboard
   ```

## 🔑 Step 7: Get Device API Key

1. **Login to your admin dashboard**:
   - Open: http://localhost:5174
   - Login with: `pruthvirajpedgaonkar039@gmail.com` / `admin123`

2. **Register your Pi device**:
   - Go to "Device Management" tab
   - Click "Register New Device"
   - Fill in:
     - Device ID: `PI_CLASSROOM_01`
     - Location: `Room A-101`
     - Type: `Raspberry Pi 4`
   - Copy the generated API key

3. **Update API key** in your Pi client code

## 🧪 Step 8: Test RFID Reader

1. **Test RFID connection**:
   ```bash
   cd ~/smart-attendance
   sudo python3 -c "
   from mfrc522 import SimpleMFRC522
   import RPi.GPIO as GPIO
   reader = SimpleMFRC522()
   print('Place RFID card near reader...')
   try:
       id, text = reader.read()
       print(f'Card ID: {id}')
       print(f'Card Text: {text}')
   finally:
       GPIO.cleanup()
   "
   ```

2. **If successful**, you should see the card ID when you place an RFID card near the reader.

## 🚀 Step 9: Run the Attendance Scanner

1. **Start the scanner**:
   ```bash
   cd ~/smart-attendance
   sudo python3 pi_client_rfid.py
   ```

2. **You should see**:
   ```
   🚀 Smart Hybrid Attendance Scanner Started
   Device ID: PI_CLASSROOM_01
   Classroom: ROOM_A_101
   Backend: http://192.168.1.100:8000
   RFID Available: Yes
   Press Ctrl+C to stop.

   📡 Scan #1 - 14:30:15
   WiFi devices: 12
     MACs: ['aa:bb:cc:dd:ee:01', 'aa:bb:cc:dd:ee:02', 'aa:bb:cc:dd:ee:03']
   Bluetooth devices: 3
     IDs: ['John-iPhone_AA:BB:CC:DD:EE:01', 'Alice-Samsung_AA:BB:CC:DD:EE:02']
   RFID card: RFID_123456789
   ✅ Attendance sent successfully!
   Students detected: 2
   Student IDs: [1, 3]
   ```

## 🔄 Step 10: Setup Auto-Start (Optional)

To start the scanner automatically on boot:

1. **Create service file**:
   ```bash
   sudo nano /etc/systemd/system/attendance-scanner.service
   ```

2. **Add content**:
   ```ini
   [Unit]
   Description=Smart Attendance Scanner
   After=network.target

   [Service]
   Type=simple
   User=root
   WorkingDirectory=/home/pi/smart-attendance
   ExecStart=/usr/bin/python3 /home/pi/smart-attendance/pi_client_rfid.py
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

3. **Enable service**:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable attendance-scanner.service
   sudo systemctl start attendance-scanner.service
   ```

4. **Check status**:
   ```bash
   sudo systemctl status attendance-scanner.service
   ```

## 🔧 Troubleshooting

### RFID Not Working
```bash
# Check SPI is enabled
lsmod | grep spi

# Check wiring with multimeter
# Verify 3.3V power on VCC pin

# Test GPIO pins
sudo python3 -c "
import RPi.GPIO as GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup(25, GPIO.OUT)  # RST pin
GPIO.output(25, GPIO.HIGH)
print('RST pin set HIGH')
GPIO.cleanup()
"
```

### WiFi Scanning Issues
```bash
# Check WiFi interface
iwconfig

# Test manual scan
sudo iwlist wlan0 scan | grep Address
```

### Bluetooth Scanning Issues
```bash
# Check Bluetooth service
sudo systemctl status bluetooth

# Test manual scan
sudo hcitool scan
```

### Network Connection Issues
```bash
# Test connection to server
curl http://YOUR_SERVER_IP:8000/

# Check Pi's IP
hostname -I
```

## 📊 Step 11: Monitor in Dashboard

1. **Login to admin dashboard**
2. **Go to "IoT Devices" tab**
3. **See your Pi device status**
4. **Monitor attendance data in real-time**

## 🎯 RFID Card Management

### Register Student RFID Cards

1. **In Admin Dashboard**:
   - Go to "Student Management"
   - Click on a student
   - Add their RFID card ID (visible in Pi logs when scanned)

2. **Test RFID attendance**:
   - Student places card near reader
   - Check dashboard for attendance record

### RFID Card Format
- The system captures RFID IDs as: `RFID_123456789`
- Map these IDs to students in the admin dashboard

## 🔐 Security Notes

- Change default passwords
- Use strong API keys
- Secure physical access to Pi
- Regular system updates
- Monitor device logs for suspicious activity

## 📞 Support

If you encounter issues:
1. Check the logs on both Pi and server
2. Verify network connectivity
3. Test each component individually
4. Check GPIO connections with multimeter

Your Smart Attendance System is now ready! 🎉