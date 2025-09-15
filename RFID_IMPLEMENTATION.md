# RFID Implementation in Smart Attendance System

## Overview

The Smart Attendance System includes RFID functionality as a backup attendance method when WiFi and Bluetooth detection methods fail. This document explains how to set up, test, and use the RFID system.

## Hardware Requirements

1. **Raspberry Pi 4** (2GB or higher recommended)
2. **MFRC522 RFID Reader Module**
3. **Jumper wires** for connections

### GPIO Connections for RC522 RFID Reader

| RC522 Pin | Raspberry Pi Pin |
|-----------|------------------|
| VCC       | 3.3V (Pin 1)     |
| RST       | GPIO 25 (Pin 22) |
| GND       | GND (Pin 6)      |
| MISO      | GPIO 9 (Pin 21)  |
| MOSI      | GPIO 10 (Pin 19) |
| SCK       | GPIO 11 (Pin 23) |
| SDA       | GPIO 8 (Pin 24)  |

## Software Setup

### 1. Install Required Libraries

```bash
# Install RFID library
pip3 install mfrc522

# Or if you encounter permission issues:
sudo pip3 install mfrc522
```

### 2. Deploy RFID Scanner to Raspberry Pi

The system includes deployment scripts to automatically set up the RFID scanner service:

```bash
# Deploy the RFID scanner service
./deploy_pi_rfid_scanner.sh

# Manage the RFID scanner service
./manage_pi_rfid_scanner.sh [start|stop|restart|status|logs|test]
```

## How RFID Attendance Works

### 1. Detection Process

1. The Raspberry Pi continuously scans for:
   - WiFi devices (primary method)
   - Bluetooth devices (secondary method)
   - RFID cards (backup method)

2. If no WiFi or Bluetooth devices are detected, but an RFID card is scanned, the system:
   - Extracts the RFID tag ID
   - Maps it to a student (based on pre-registered RFID tags)
   - Sends an approval request to the teacher

### 2. Teacher Approval Workflow

1. When an RFID card is scanned without WiFi/Bluetooth detection:
   - An approval request is sent to the backend
   - Teachers receive the request in their dashboard
   - Teachers can approve or reject the request

2. Approval Information:
   - Student name and ID
   - RFID tag used
   - Timestamp of scan
   - Classroom location
   - Reason for RFID usage

### 3. Attendance Recording

When a teacher approves an RFID request:
- Attendance is recorded with the RFID method
- Late status is determined based on class schedule
- The attendance is stored in the system

## Testing RFID Functionality

### 1. Backend Testing

Run the test script to verify RFID functionality:

```bash
python3 test_rfid_functionality.py
```

This script tests:
- Creating RFID approval requests
- Retrieving pending approvals
- Approving RFID attendance

### 2. Pi-side Testing

On the Raspberry Pi, you can run a single test scan:

```bash
# Run a single test scan
./manage_pi_rfid_scanner.sh test

# View real-time logs
./manage_pi_rfid_scanner.sh logs
```

## API Endpoints

### RFID Approval Requests

- `POST /attendance/rfid-approval-request` - Create approval request
- `GET /attendance/rfid-approvals/pending` - Get pending approvals
- `POST /attendance/rfid-approvals/{id}/approve` - Approve request
- `POST /attendance/rfid-approvals/{id}/reject` - Reject request

### Response Format

Successful approval request:
```json
{
  "message": "RFID approval request created successfully",
  "approval_id": 1,
  "status": "pending",
  "student_name": "John Student"
}
```

Successful approval:
```json
{
  "message": "RFID attendance approved and recorded successfully",
  "approval_id": 1,
  "attendance_record_id": 50,
  "student_name": "John Student",
  "status": "present"
}
```

## Troubleshooting

### Common Issues

1. **RFID Library Not Found**
   - Solution: Install the mfrc522 library
   - Command: `pip3 install mfrc522`

2. **GPIO Permissions**
   - Solution: Run the script with sudo
   - Command: `sudo python3 pi_client_rfid.py`

3. **No RFID Detection**
   - Check GPIO connections
   - Verify RFID card is working
   - Check logs for errors

### Checking Service Status

```bash
# On the Raspberry Pi
sudo systemctl status pi_rfid_scanner.service

# View logs
sudo journalctl -u pi_rfid_scanner.service -f
```

## Security Considerations

1. **RFID Tag Security**
   - RFID tags can be cloned, so use them only as backup
   - Always require teacher approval for RFID attendance

2. **Approval Process**
   - Teachers should verify student presence before approval
   - All approvals are logged for audit purposes

3. **Data Transmission**
   - Use secure connections (Tailscale VPN recommended)
   - Validate all incoming data

## Best Practices

1. **Student Registration**
   - Register each student's RFID tag in the system
   - Maintain a mapping of RFID tags to student IDs

2. **Teacher Training**
   - Train teachers on when to approve/reject RFID requests
   - Establish clear guidelines for RFID usage

3. **System Monitoring**
   - Regularly check logs for errors
   - Monitor RFID usage patterns
   - Review approval statistics

## Future Enhancements

1. **Enhanced RFID Security**
   - Implement encrypted RFID tags
   - Add PIN verification for RFID cards

2. **Improved User Experience**
   - Add visual feedback on Pi for RFID scanning
   - Implement LED indicators for scan status

3. **Analytics**
   - Track RFID usage statistics
   - Identify patterns in RFID requests