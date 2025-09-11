# 🍓 Raspberry Pi Connection Guide
## Smart Hybrid Attendance System - Himanshu's Setup

## ✅ CURRENT STATUS
- **Your Pi**: Detected at `100.73.20.56` (Tailscale network)
- **Backend**: Running at `http://100.104.166.12:8000` 
- **Frontend**: Running at `http://localhost:5180`
- **Device ID**: `PI_HIMANSHU_MAIN`
- **Classroom**: `ROOM_A_101`

## 🚀 QUICK SETUP (3 Methods)

### Method 1: Direct SSH Transfer (Recommended)
```bash
# On your Pi, create directory
ssh pi@100.73.20.56
mkdir -p ~/smart-attendance
exit

# From this computer, transfer files
cd /Users/pruthviraj/smart-attendance/pi_setup_files
scp pi_client_rfid_himanshu.py pi@100.73.20.56:~/smart-attendance/
scp requirements.txt pi@100.73.20.56:~/smart-attendance/
scp setup_guide.md pi@100.73.20.56:~/smart-attendance/
```

### Method 2: USB Drive
1. Copy these files to USB drive:
   - `pi_client_rfid_himanshu.py`
   - `requirements.txt`
   - `setup_guide.md`
2. Insert USB into Pi
3. Copy files: `cp /media/pi/*/pi_*.py ~/smart-attendance/`

### Method 3: Manual Copy-Paste
1. SSH into Pi: `ssh pi@100.73.20.56`
2. Create file: `nano ~/smart-attendance/pi_client_rfid.py`
3. Copy content from `pi_client_rfid_himanshu.py` (16KB file)

## 📋 ON YOUR RASPBERRY PI

### 1. Install Required Packages
```bash
sudo apt update
sudo apt install -y python3-pip python3-dev
sudo apt install -y wireless-tools net-tools bluetooth bluez arp-scan
```

### 2. Install Python Dependencies  
```bash
pip3 install requests --user
```

### 3. Optional: RFID Support (if you have MFRC522 reader)
```bash
sudo apt install -y python3-rpi.gpio
pip3 install mfrc522 --user
```

### 4. Make Sure Tailscale is Running
```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

### 5. Run the Scanner
```bash
cd ~/smart-attendance
sudo python3 pi_client_rfid_himanshu.py
```

## 🔍 VERIFICATION

### On Your Computer - Check Web Dashboard:
1. Open: `http://localhost:5180`
2. Login: `dandekarhimanshu2006@gmail.com` / `password123`
3. Go to: **Admin Dashboard → Device Management**
4. Look for: `PI_HIMANSHU_MAIN` in device list

### Expected Pi Output:
```
🚀 Starting Smart Hybrid Attendance Scanner
Device ID: PI_HIMANSHU_MAIN
Classroom: ROOM_A_101
Backend: http://100.104.166.12:8000
✅ Backend connection successful
🔄 Scan #1 - 14:30:15
📡 Scanning WiFi devices...
🔵 Scanning Bluetooth devices...
📤 Sending attendance data to backend...
✅ Attendance data sent successfully!
```

## 🎯 HOW IT WORKS

1. **Pi scans for devices every 30 seconds**:
   - WiFi MAC addresses (Primary method)
   - Bluetooth device IDs (Secondary method) 
   - RFID cards (Backup method)

2. **Sends data to your website backend**:
   - `http://100.104.166.12:8000/api/attendance`

3. **Backend processes according to your project logic**:
   - Validates "is it class time?"
   - Matches devices to registered students
   - Creates attendance records
   - Updates dashboards in real-time

4. **You see results in web dashboard**:
   - Admin: Full system control
   - Teacher: Class monitoring and RFID approvals
   - Student: Personal attendance tracking

## 🛠 TROUBLESHOOTING

### Pi Cannot Connect to Backend
```bash
# Test connection from Pi
curl http://100.104.166.12:8000/

# Check Tailscale status
tailscale status
```

### WiFi Scanning Issues
```bash
# Check WiFi interface
iwconfig

# Test scanning
sudo arp-scan -l
sudo iwlist wlan0 scan
```

### Bluetooth Issues
```bash
# Check Bluetooth
sudo hciconfig -a
sudo hciconfig hci0 up
sudo hcitool scan
```

### Permission Issues
```bash
# Run with sudo (required for network scanning)
sudo python3 pi_client_rfid_himanshu.py
```

## 📱 REGISTER YOUR DEVICES

To test the system, register your device in the Student Dashboard:
1. Login as student: `dandekarhimanshu2006@gmail.com`
2. Go to: **Device Registration** tab
3. Add your laptop MAC: `60:ff:9e:3c:dd:28`
4. Add Bluetooth ID: `LAPTOP-A28EQQJL_60:ff:9e:3c:dd:29`

## 🎉 SUCCESS CHECKLIST

- [ ] Pi is connected to Tailscale network
- [ ] Scanner script is running on Pi 
- [ ] Backend shows Pi connection in logs
- [ ] Web dashboard shows device activity
- [ ] Student devices are registered
- [ ] Attendance records are being created
- [ ] Real-time updates appear in dashboards

**Your Smart Hybrid Attendance System is now fully connected! 🚀**