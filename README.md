# 🎓 Smart Hybrid Attendance System

A comprehensive IoT-based attendance management system with **hybrid verification** (WiFi + Bluetooth + RFID), real-time analytics, and role-based dashboards.

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │────│   Backend       │────│    Firebase     │
│   (React)       │    │  (FastAPI)      │    │ (Authentication)│
│                 │    │                 │    │                 │
│ • Admin Panel   │    │ • User Mgmt     │    │ • JWT Tokens    │
│ • Teacher View  │    │ • IoT Gateway   │    │ • Email/Pass    │
│ • Student View  │    │ • Analytics     │    │ • Role Control  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
       │                         │
       │                         │
       ▼                         ▼
┌─────────────────┐    ┌─────────────────┐
│ Analytics &     │    │ Raspberry Pi    │
│ Export Tools    │    │ IoT Devices     │
│                 │    │                 │
│ • Charts/Graphs │    │ • WiFi Scanning │
│ • CSV/PDF       │    │ • Bluetooth     │
│ • Trends        │    │ • RFID Reader   │
└─────────────────┘    └─────────────────┘
```

## ✨ **NEW** Hybrid Verification Features

### 🔄 **Multi-Method Detection**
- **Primary**: WiFi MAC Address Detection
- **Secondary**: Bluetooth Device Scanning  
- **Backup**: RFID Card Reader (teacher-controlled)
- **Smart Logic**: Attendance marked if ANY method detects student

### 🛡️ **Anti-Proxy Security** 
- Students must register their personal devices (phone, laptop, etc.)
- Multiple device verification reduces proxy attendance
- RFID only activated when teacher permits (for emergencies)

### 📊 **Advanced Analytics**
- **Real-time Dashboards** for all user types
- **Weekly/Monthly Trends** with interactive charts
- **Low Attendance Alerts** (< 75% threshold)
- **Export Capabilities** (CSV, PDF, Excel)

## 🎯 **Role-Based Access Control**

### 👨‍💼 **Admin Dashboard**
- **User Management**: Add/remove students, teachers, admins
- **IoT Device Registry**: Register/manage Raspberry Pi devices
- **API Key Management**: Rotate security keys for devices
- **System Monitoring**: View all attendance data and logs
- **Security Controls**: Device activation/deactivation

### 👨‍🏫 **Teacher Dashboard** 
- **Class Overview**: Real-time attendance status
- **Individual Student Analytics**: Detailed performance tracking
- **Attendance Trends**: Weekly/monthly graphs and statistics
- **Alert System**: Highlight students with <75% attendance
- **Export Tools**: Generate CSV reports for administration
- **Filter & Search**: Find specific student records quickly

### 👨‍🎓 **Student Dashboard**
- **Personal Analytics**: Individual attendance trends and statistics
- **Performance Tracking**: Visual charts of attendance history
- **Alert Notifications**: Low attendance warnings
- **Export Reports**: Download PDF summary of attendance
- **Device Management**: View registered devices

## 🚀 **Quick Start Guide**

### Prerequisites
- Python 3.8+
- Node.js 16+
- Firebase account
- Raspberry Pi 4 (for IoT features)

### 1. **Backend Setup**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. **Frontend Setup**  
```bash
cd frontend
npm install
npm run dev
```

### 3. **Firebase Configuration**
Follow the detailed guide in [`FIREBASE_SETUP.md`](./FIREBASE_SETUP.md)

### 4. **IoT Device Setup** (Raspberry Pi)
```bash
cd pi
python pi_client.py
```

## 🔧 **API Endpoints**

### **Authentication**
- `POST /auth/verify-token` - Verify Firebase token
- `GET /auth/me` - Get current user info

### **User Management**
- `GET /users` - List all users
- `POST /users` - Create new user 
- `GET /users/{id}` - Get user by ID
- `GET /users/email/{email}` - Get user by email

### **IoT Devices**
- `GET /devices` - List IoT devices (Admin only)
- `POST /devices` - Register new device (Admin only)
- `POST /devices/{id}/rotate-key` - Rotate API key (Admin only)

### **Attendance System**
- `POST /api/attendance` - **NEW** IoT endpoint for hybrid data
- `POST /attendance` - Manual attendance marking
- `GET /attendance/user/{id}` - Get user attendance
- `GET /attendance/class` - Get class overview
- `GET /attendance/analytics/{id}` - **NEW** Detailed analytics

### **Student Devices**
- `POST /student-devices` - Register student device
- `GET /student-devices/{email}` - Get student's devices

## 📱 **IoT Integration**

### **Raspberry Pi Payload Structure**
```json
{
  "device_id": "PI_20250910_DEMO01",
  "classroom_id": "ROOM_A_101", 
  "mac_addresses": ["aa:bb:cc:dd:ee:01", "aa:bb:cc:dd:ee:02"],
  "bluetooth_ids": ["John-iPhone-BT001", "Alice-Samsung-BT002"],
  "rfid_tag": "RFID_USER_123",
  "timestamp": "2025-09-10T17:30:00Z",
  "api_key": "secure_api_key_here"
}
```

### **Detection Logic**
1. **WiFi Scan**: Raspberry Pi scans for registered MAC addresses
2. **Bluetooth Scan**: Detects paired/discoverable devices  
3. **RFID Backup**: Only when teacher enables for emergencies
4. **Smart Processing**: Attendance marked if ANY method succeeds
5. **Duplicate Prevention**: One attendance record per student per day

## 📊 **Analytics & Reporting**

### **Real-time Charts** (using Chart.js)
- Line charts for attendance trends
- Doughnut charts for present/absent ratios
- Bar charts for student performance comparison
- Weekly/monthly breakdowns

### **Export Formats**
- **CSV**: Spreadsheet-compatible attendance data
- **PDF**: Formatted reports with charts and summaries
- **Print**: Browser-based printing for physical copies

## 🎨 **Modern UI/UX**

- **Responsive Design**: Works on desktop, tablet, and mobile
- **TailwindCSS**: Modern, clean interface design
- **Interactive Charts**: Hover effects and data tooltips
- **Real-time Updates**: Live data refresh every 30 seconds
- **Status Indicators**: Color-coded attendance status
- **Alert Systems**: Visual warnings for low attendance

## 👥 **Demo Users**

| **Email** | **Password** | **Role** | 
|-----------|--------------|----------|
| admin@test.com | password123 | Admin |
| teacher@test.com | password123 | Teacher |
| student@test.com | password123 | Student |
| alice@test.com | password123 | Student |
| bob@test.com | password123 | Student |

## 🔐 **Security Features**

- **Firebase Authentication**: Secure email/password login
- **JWT Token Validation**: Backend API protection
- **Role-based Access**: Strict permission controls
- **API Key Rotation**: Regular security key updates
- **Device Registration**: Prevent unauthorized device usage

## 📁 **Project Structure**

```
smart-attendance/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── main.py         # Application entry point
│   │   ├── auth.py         # Firebase authentication
│   │   ├── users.py        # User management
│   │   ├── devices.py      # IoT device management  
│   │   ├── attendance.py   # Hybrid attendance system
│   │   └── utils.py        # Utility functions
│   └── requirements.txt    # Python dependencies
├── frontend/               # React frontend
│   ├── src/
│   │   ├── pages/
│   │   │   ├── AdminDashboard.jsx     # Admin panel
│   │   │   ├── TeacherDashboard.jsx   # Teacher analytics
│   │   │   ├── StudentDashboard.jsx   # Student view
│   │   │   └── Login.jsx              # Authentication
│   │   ├── App.jsx         # Main application
│   │   ├── api.js          # API client
│   │   └── firebaseConfig.js
│   └── package.json        # Node dependencies
├── pi/                     # Raspberry Pi IoT client
│   └── pi_client.py        # Hybrid scanning simulation
├── FIREBASE_SETUP.md       # Firebase configuration guide
└── README.md               # This file
```

## 🚨 **Troubleshooting**

### **Common Issues**

1. **CORS Errors**
   - Ensure frontend URL is in Firebase authorized domains
   - Check backend CORS middleware configuration

2. **Firebase Authentication**
   - Verify Firebase config in `firebaseConfig.js` 
   - Ensure service account JSON is in backend directory

3. **API Connection Issues**
   - Confirm backend is running on port 8000
   - Check API base URL in frontend configuration

4. **IoT Device Registration**
   - Use Admin dashboard to register devices
   - Verify API keys are correctly configured

### **Debug Mode**
```bash
# Backend with debug logging
uvicorn app.main:app --reload --log-level debug

# Check device registrations
curl http://127.0.0.1:8000/devices

# Test IoT endpoint
curl -X POST http://127.0.0.1:8000/api/attendance -H "Content-Type: application/json" -d '{...}'
```

## 🌟 **What Makes This System Unique**

1. **🔄 Hybrid Verification**: First system to combine WiFi + Bluetooth + RFID
2. **🛡️ Anti-Proxy Design**: Multiple device registration prevents cheating
3. **📊 Advanced Analytics**: Real-time charts and trend analysis
4. **🎯 Role Separation**: Distinct interfaces for Admin/Teacher/Student
5. **⚡ Real-time Updates**: Live attendance monitoring
6. **📱 Modern Tech Stack**: React + FastAPI + Firebase + Chart.js
7. **🔐 Enterprise Security**: JWT tokens, API keys, role-based access

## 🤝 **Contributing**

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 **Acknowledgments**

- **Firebase** for seamless authentication
- **FastAPI** for high-performance backend APIs
- **React** for dynamic user interfaces
- **Chart.js** for beautiful data visualizations
- **TailwindCSS** for modern UI design
- **Raspberry Pi Foundation** for IoT capabilities

---

## 🚀 **Ready to Deploy?**

1. ✅ **Backend**: Running with hybrid IoT support
2. ✅ **Frontend**: Responsive dashboards for all roles 
3. ✅ **Authentication**: Firebase integration complete
4. ✅ **Analytics**: Real-time charts and export features
5. ✅ **IoT Integration**: Raspberry Pi hybrid scanning
6. ✅ **Security**: Role-based access and API protection

**🎯 Your smart attendance system is ready for production!**