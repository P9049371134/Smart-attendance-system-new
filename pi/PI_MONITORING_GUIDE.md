# 📊 Raspberry Pi Output Monitoring Guide

## 🎯 How to See Your Pi Scanner Output

You have **4 different ways** to monitor your Raspberry Pi scanner output and see it on your website.

---

## 📺 Method 1: Real-time Web Dashboard (Recommended)

### **View in Your Admin Dashboard:**

1. **Go to your admin panel**: http://localhost:5174
2. **Login**: `pruthvirajpedgaonkar039@gmail.com` / `admin123`
3. **Click "Attendance Logs" tab**
4. **See real-time data**:
   - ✅ Live Pi scanner output (terminal-style)
   - 📊 Device status dashboard
   - 📋 Today's attendance records
   - 🔄 Auto-refresh every 5 seconds

### **What You'll See:**
```
[14:30:15] Pi Scanner #PI_CLASSROOM_01
🌐 WiFi devices: 12
📶 Bluetooth devices: 3
💳 RFID: RFID_123456
✅ Students detected: 2
---
```

---

## 🖥️ Method 2: SSH Real-time Monitoring

### **Monitor Pi Output via SSH:**

```bash
# Use the monitoring script
cd /Users/pruthviraj/smart-attendance/pi
./monitor_pi_output.sh YOUR_PI_TAILSCALE_IP

# Or manually SSH and monitor
ssh pruthviraj@YOUR_PI_IP
sudo python3 ~/smart-attendance/pi_client_rfid.py
```

### **What You'll See:**
```
🚀 Smart Hybrid Attendance Scanner Started
   Device ID: PI_CLASSROOM_01
   Classroom: ROOM_A_101
   Backend: http://100.x.x.x:8000
   RFID Available: Yes
   Press Ctrl+C to stop.

📡 Scan #1 - 14:30:15
   WiFi devices: 12
     MACs: ['aa:bb:cc:dd:ee:01', 'aa:bb:cc:dd:ee:02']
   Bluetooth devices: 3
     IDs: ['John-iPhone_AA:BB:CC:DD:EE:01']
   RFID card: RFID_123456
✅ Attendance sent successfully!
   Students detected: 2
   Student IDs: [1, 3]
```

---

## 📱 Method 3: Background Monitoring

### **Start Scanner in Background:**

```bash
# SSH to your Pi
ssh pruthviraj@YOUR_PI_IP

# Start scanner in background
cd ~/smart-attendance
sudo python3 pi_client_rfid.py > scanner.log 2>&1 &

# Monitor logs in real-time
tail -f scanner.log

# Check if running
ps aux | grep pi_client_rfid
```

### **Auto-start on Boot:**
```bash
# Enable auto-start service
sudo systemctl enable attendance-scanner
sudo systemctl start attendance-scanner

# Check status
sudo systemctl status attendance-scanner

# View logs
sudo journalctl -u attendance-scanner -f
```

---

## 🌐 Method 4: Web API Monitoring

### **Check Pi Status via API:**

```bash
# Check recent detections
curl http://localhost:8000/attendance/recent

# Check devices status
curl http://localhost:8000/devices
```

### **Integration in Your Website:**

The admin dashboard automatically fetches:
- Real-time device detections
- Scanner status
- Attendance records
- Device health metrics

---

## 🔧 Troubleshooting Pi Output

### **No Output Showing?**

1. **Check if Pi scanner is running:**
   ```bash
   ssh pruthviraj@YOUR_PI_IP
   ps aux | grep pi_client_rfid
   ```

2. **Check network connection:**
   ```bash
   # On Pi, test connection to your Mac
   ping YOUR_MAC_IP
   curl http://YOUR_MAC_IP:8000/
   ```

3. **Check configuration:**
   ```bash
   # On Pi
   cat ~/smart-attendance/config.py
   # Verify BACKEND_URL and API_KEY are correct
   ```

4. **Check permissions:**
   ```bash
   # Make sure SPI is enabled for RFID
   lsmod | grep spi
   
   # Check if running as root
   sudo python3 pi_client_rfid.py
   ```

### **Common Issues:**

| Issue | Solution |
|-------|----------|
| Scanner not detecting WiFi | Run as root: `sudo python3 pi_client_rfid.py` |
| RFID not working | Check wiring and SPI enable |
| Can't connect to server | Verify BACKEND_URL in config.py |
| Permission denied | Run with sudo |
| No Bluetooth | Install: `sudo apt install bluez bluez-tools` |

---

## 📊 Real-time Monitoring Commands

### **Quick Status Check:**
```bash
# Use the monitoring script
./monitor_pi_output.sh YOUR_PI_IP

# Manual commands
ssh pruthviraj@YOUR_PI_IP "
    echo 'Scanner Status:'
    pgrep -f pi_client_rfid.py && echo 'RUNNING' || echo 'STOPPED'
    
    echo 'System Status:'
    uptime
    vcgencmd measure_temp
    free -h
"
```

### **Live Output Stream:**
```bash
# Stream live output
ssh pruthviraj@YOUR_PI_IP "tail -f ~/smart-attendance/scanner.log"

# Or start fresh session
ssh pruthviraj@YOUR_PI_IP "cd ~/smart-attendance && sudo python3 pi_client_rfid.py"
```

---

## 🎯 Expected Output Examples

### **Successful Scan:**
```
📡 Scan #5 - 14:32:45
   WiFi devices: 8
     MACs: ['aa:bb:cc:dd:ee:01', 'aa:bb:cc:dd:ee:02', 'aa:bb:cc:dd:ee:03']
   Bluetooth devices: 2
     IDs: ['John-iPhone_AA:BB:CC:DD:EE:01', 'Alice-Samsung_AA:BB:CC:DD:EE:02']
   RFID: No scan
✅ Attendance sent successfully!
   Students detected: 3
   Student IDs: [1, 2, 3]
```

### **RFID Detection:**
```
📡 Scan #6 - 14:33:00
   WiFi devices: 5
   Bluetooth devices: 1
   RFID card: RFID_987654321
✅ Attendance sent successfully!
   Students detected: 1
   Student IDs: [4]
```

### **Error Handling:**
```
📡 Scan #7 - 14:33:15
   WiFi devices: 0
   Bluetooth devices: 0
   RFID: No scan
❌ Network error: Connection timeout
⚠️  Failed to send data, will retry next scan
```

---

## 🎛️ Dashboard Features

Your admin dashboard shows:

### **Live Scanner Terminal:**
- Real-time terminal output from Pi
- Color-coded status messages
- Timestamp for each scan
- Device detection counts

### **Device Status Panel:**
- Online/offline status
- Last scan time
- Total scans today
- Recent activity log

### **Attendance Table:**
- Real-time attendance records
- Detection method (WiFi/Bluetooth/RFID)
- Student information
- Timestamp and status

---

## 📞 Getting Help

If you don't see output:

1. **Check the web dashboard first** - it should show live data
2. **Use the monitoring script** - `./monitor_pi_output.sh YOUR_PI_IP`
3. **SSH manually** - `ssh pruthviraj@YOUR_PI_IP`
4. **Check logs** - Look for error messages in terminal output

**Your Pi output should appear in both the web dashboard AND the SSH terminal in real-time!** 🎉