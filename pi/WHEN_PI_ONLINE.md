# When Pi Comes Online - Complete Setup Guide
# ===========================================

## 🔌 Step 1: Power On and Connect Pi
1. Power on your Raspberry Pi
2. Ensure it's connected to WiFi/Ethernet
3. Verify Tailscale is running: `tailscale status`

## 🌐 Step 2: Get Pi's IP Address
```bash
# On Pi, check Tailscale IP:
tailscale ip -4

# Or check local network IP:
hostname -I
```

## 📁 Step 3: Transfer Files to Pi
```bash
# On your Mac, run:
cd /Users/pruthviraj/smart-attendance/pi
./smart_transfer_to_pi.sh
```

## 🧪 Step 4: Test Pi Setup
```bash
# SSH to Pi:
ssh pruthviraj@PI_IP

# Run test scanner:
cd /home/pruthviraj/smart-attendance
python3 pi_test_scanner.py
```

## 🚀 Step 5: Start Full Scanner
```bash
# Manual test:
sudo python3 smart_pi_scanner.py

# Or start as service:
sudo systemctl start smart-attendance-scanner.service
```

## 📊 Step 6: Monitor Results
```bash
# Watch logs:
sudo journalctl -u smart-attendance-scanner.service -f

# Check status:
sudo systemctl status smart-attendance-scanner.service
```

## 🎯 Expected Results
The scanner should:
- Detect Himanshu's laptop (60:ff:9e:3c:dd:28)
- Send data to backend (http://100.104.166.12:8000)
- Mark attendance automatically
- Show results in web dashboard

## 🛠️ Troubleshooting
If issues occur:
1. Check Pi connectivity: `ping 100.104.166.12`
2. Verify tools installed: `which iwlist hcitool nmap`
3. Check permissions: `sudo iwlist wlan0 scan`
4. Test backend: `curl http://100.104.166.12:8000/users`

All files are ready in the pi folder!