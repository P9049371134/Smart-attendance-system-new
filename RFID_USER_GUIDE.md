# Smart Attendance System - RFID User Guide

## For Students

### How to Use RFID for Attendance

1. **When to Use RFID**
   - Use RFID only when your device is not detected by WiFi or Bluetooth
   - RFID is a backup method - WiFi/Bluetooth detection is preferred

2. **Scanning Your RFID Card**
   - Approach your RFID card to the scanner (within 2-3 cm)
   - Hold it steady until you see a light or hear a beep
   - The system will automatically process your attendance

3. **After Scanning**
   - Wait for teacher approval (if required)
   - Check your attendance status in the student dashboard
   - Contact your teacher if attendance is not recorded

### What Happens When You Scan

1. **Automatic Detection**
   - Your RFID tag is read by the scanner
   - The system identifies you based on your registered RFID tag
   - If WiFi/Bluetooth detection worked, no RFID approval is needed

2. **Teacher Approval**
   - If WiFi/Bluetooth detection failed, a teacher approval is required
   - Your teacher will receive a notification to approve your attendance
   - Approval may take a few minutes during class

## For Teachers

### Managing RFID Approvals

1. **Viewing Pending Approvals**
   - Log into the teacher dashboard
   - Navigate to the "RFID Approvals" tab
   - You'll see a list of pending RFID requests

2. **Approving Attendance**
   - Verify the student is physically present in class
   - Check the timestamp and classroom location
   - Click "Approve" to confirm attendance
   - Add a comment if needed

3. **Rejecting Requests**
   - If a student is not present, click "Reject"
   - Provide a reason for rejection
   - The student will be notified of the rejection

### Approval Guidelines

**✅ Approve When:**
- Student is physically present in the classroom
- RFID scan timestamp is reasonable for the class time
- No suspicious activity is detected

**❌ Reject When:**
- Student is not physically present
- Timestamp or location seems suspicious
- Fraudulent activity is suspected

## For Administrators

### Setting Up RFID System

1. **Hardware Setup**
   - Connect the MFRC522 RFID reader to the Raspberry Pi
   - Use the correct GPIO connections (refer to technical documentation)
   - Power on the Pi and ensure the reader is detected

2. **Software Deployment**
   - Run the deployment script: `./deploy_pi_rfid_scanner.sh`
   - Verify the service is running: `./manage_pi_rfid_scanner.sh status`
   - Check logs for any errors: `./manage_pi_rfid_scanner.sh logs`

3. **Student Registration**
   - Register each student's RFID tag in the system
   - Map RFID tags to student IDs
   - Verify the mapping works correctly

### Monitoring and Maintenance

1. **Regular Checks**
   - Monitor the RFID scanner service status
   - Review logs for errors or issues
   - Check approval statistics

2. **Troubleshooting**
   - If RFID scanning fails, check GPIO connections
   - Ensure the mfrc522 library is properly installed
   - Restart the service if needed: `./manage_pi_rfid_scanner.sh restart`

## Frequently Asked Questions

### Q: Why do I need teacher approval for RFID?
A: RFID is a backup method, and teacher approval ensures attendance accuracy and prevents fraud.

### Q: What if my RFID card doesn't work?
A: Contact your administrator to check if your card is properly registered in the system.

### Q: How long does teacher approval take?
A: Approval typically happens within minutes during class. If delayed, contact your teacher.

### Q: Can someone else use my RFID card?
A: RFID cards should only be used by their registered owner. Misuse can be detected and addressed.

### Q: What if I forget my RFID card?
A: The system primarily uses WiFi and Bluetooth detection. RFID is only needed as a backup.

## Support

For technical issues:
- Contact your system administrator
- Check the system logs for error messages
- Refer to the technical documentation

For usage questions:
- Ask your teacher for guidance
- Review this user guide
- Contact support if problems persist