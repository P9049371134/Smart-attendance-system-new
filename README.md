# Smart Attendance System

An IoT-based hybrid attendance system with AI analytics, real-time device detection, and comprehensive admin management.

## 🏷️ New: RFID Backup Attendance System

**Enhanced attendance with RFID backup method for reliable student tracking!**
- RFID card scanning as backup when WiFi/Bluetooth detection fails
- Teacher approval workflow for secure attendance verification
- Complete hardware and software integration guide
- Real-time RFID scanning with the MFRC522 reader module
- Automated deployment and management scripts

## 🚀 Quick Deployment

To deploy your website for FREE 24/7 access:

1. **Check deployment readiness:**
   ```bash
   python3 system_status_check.py
   ```

2. **Launch the complete system:**
   ```bash
   ./launch_complete_system.sh
   ```

3. **Follow the interactive guide**

## 🍓 New: Verified Raspberry Pi Connection

**Connect your Raspberry Pi with verification to ensure real connections!**
- Admin-only verified Pi connection with real-time validation
- Automatic network verification (ping, SSH port check)
- Real-time connection status monitoring
- Tailscale IP support (100.73.20.56)
- No fake or duplicate devices - only verified connections

To use the verified Pi connection feature:
1. Log in to the admin dashboard
2. Go to the "IoT Devices" tab
3. Register a new device or select an existing one
4. Enter your Pi's IP address and click "Connect Pi"
5. The system will verify the connection is real and working
6. Check the "Live Pi Scanner Output" in the Attendance tab to see real-time scanning

See [PI_CONNECTION_VERIFICATION_GUIDE.md](file:///Users/pruthviraj/smart-attendance/PI_CONNECTION_VERIFICATION_GUIDE.md) for details.

## 📚 Documentation

- **YOUR_LAUNCH_INSTRUCTIONS.md** - Your main launch guide
- **FULL_SOLUTION_SUMMARY.md** - Complete solution overview
- **LAUNCH_YOUR_WEBSITE.md** - Detailed launch instructions
- **NEXT_STEPS_DEPLOYMENT.md** - Step-by-step deployment
- **COMPLETE_DEPLOYMENT_OVERVIEW.md** - Full deployment overview
- **FINAL_DEPLOYMENT_SUMMARY.md** - Deployment summary
- **RENDER_DEPLOYMENT_STEP_BY_STEP.md** - Render.com deployment
- **SIMPLE_RENDER_DEPLOYMENT_GUIDE.md** - Simplified deployment
- **AUTOMATION_GUIDE.md** - Raspberry Pi automation
- **PI_CONNECTION_FEATURE.md** - Pi connection feature guide
- **PI_CONNECTION_VERIFICATION_GUIDE.md** - Verified connection guide
- **RFID_IMPLEMENTATION.md** - Complete RFID implementation guide
- **RFID_QUICK_START.md** - Quick start guide for RFID setup
- **RFID_USER_GUIDE.md** - User guide for RFID functionality

## 🎯 Features

- 🍓 Raspberry Pi real-time device scanning with verification
- 📧 OTP-based authentication
- 👥 Comprehensive admin management
- 🤖 AI-powered analytics
- 📊 Advanced dashboards
- 🔐 Hybrid attendance verification
- 🏷️ RFID backup attendance system
- 🔑 Security & audit features
- 📈 Export & reporting tools

## 📱 Admin Access

- Email: pruthvirajpedgaonkar039@gmail.com
- Password: Pruthviraj@123

## 🛠️ Development

### Backend
```bash
cd backend
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm run dev
```

## 🚀 Deployment Scripts

- `./launch_complete_system.sh` - Launch everything with one command
- `./start_deployment.sh` - Interactive deployment assistant
- `./deploy_to_render.sh` - Quick deployment to Render.com
- `./transfer_to_pi.sh` - Transfer files to Raspberry Pi
- `./pi_setup_automation.sh` - Setup Pi automation system
- `./deploy_pi_rfid_scanner.sh` - Deploy RFID scanner to Raspberry Pi
- `./manage_pi_rfid_scanner.sh` - Manage RFID scanner service

## 📋 Verification Scripts

- `python3 system_status_check.py` - Final system check
- `python3 simple_verify.py` - Simple verification