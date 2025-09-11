# Smart Attendance System - Pi Integration Files
# =============================================

This folder contains all files needed for Raspberry Pi integration with the Smart Attendance System.

## 📁 File Structure

### Core Scanner Files
- `smart_pi_scanner.py` - Main Pi scanner with WiFi, Bluetooth, and network scanning
- `complete_pi_setup.sh` - Complete Pi setup script with dependencies and configuration
- `smart_transfer_to_pi.sh` - Transfer script to deploy scanner to Pi

### Configuration Files
- `pi_config.json` - Configuration file for Pi scanner settings
- `requirements.txt` - Python dependencies for Pi
- `systemd_service.txt` - Systemd service configuration

### Utility Scripts
- `pi_test_scanner.py` - Quick test script to verify Pi functionality
- `pi_monitor.py` - Real-time monitoring script for Pi status
- `pi_backup_scanner.py` - Backup scanner with simplified functionality

### Setup Instructions
- `README_PI_SETUP.md` - Detailed setup instructions
- `TROUBLESHOOTING.md` - Common issues and solutions

## 🚀 Quick Start (When Pi is Online)

1. **Transfer files to Pi:**
   ```bash
   ./smart_transfer_to_pi.sh
   ```

2. **SSH to Pi and run setup:**
   ```bash
   ssh pruthviraj@100.73.20.56
   cd /home/pruthviraj/smart-attendance
   sudo ./complete_pi_setup.sh
   ```

3. **Start scanning:**
   ```bash
   ./start_scanner.sh
   ```

## 🎯 Target Configuration

**Primary Target Device:**
- Device: Himanshu's Laptop
- MAC Address: 60:ff:9e:3c:dd:28
- Bluetooth: 60:ff:9e:3c:dd:29
- Student Email: dandekarhimanshu2006@gmail.com

**Backend Configuration:**
- Backend URL: http://100.104.166.12:8000 (Tailscale)
- Device ID: raspberrypi_classroom_1
- Classroom: CS101

## 📊 Verification Priority

1. **WiFi MAC Detection** (Primary)
2. **Bluetooth Detection** (Secondary)
3. **RFID Backup** (Teacher approval required)

All files are ready for deployment when Pi comes online!