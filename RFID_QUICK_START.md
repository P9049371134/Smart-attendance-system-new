# RFID Quick Start Guide

## Getting Started with RFID in Smart Attendance System

This guide will help you quickly implement RFID functionality in your existing Smart Attendance System.

## Prerequisites

1. **Hardware:**
   - Raspberry Pi 4 with WiFi and Bluetooth
   - MFRC522 RFID Reader Module
   - Jumper wires

2. **Software:**
   - Python 3.7+
   - pip package manager
   - Smart Attendance System (backend and frontend)

## Step 1: Hardware Setup

1. Connect the MFRC522 RFID reader to your Raspberry Pi using these GPIO connections:

   ```
   RC522 Pin → Raspberry Pi Pin
   VCC       → 3.3V (Pin 1)
   RST       → GPIO 25 (Pin 22)
   GND       → GND (Pin 6)
   MISO      → GPIO 9 (Pin 21)
   MOSI      → GPIO 10 (Pin 19)
   SCK       → GPIO 11 (Pin 23)
   SDA       → GPIO 8 (Pin 24)
   ```

2. Power on your Raspberry Pi and verify the connections.

## Step 2: Software Installation

1. Install the required RFID library on your Raspberry Pi:

   ```bash
   sudo pip3 install mfrc522
   ```

2. If you encounter permission issues, try:

   ```bash
   pip3 install --break-system-packages mfrc522
   ```

## Step 3: Deploy RFID Scanner

1. Copy the RFID scanner script to your Raspberry Pi:

   ```bash
   scp pi/pi_client_rfid.py pi@your_pi_ip:/home/pi/
   ```

2. Make the script executable:

   ```bash
   chmod +x /home/pi/pi_client_rfid.py
   ```

3. Create a systemd service file (`pi_rfid_scanner.service`):

   ```ini
   [Unit]
   Description=Smart Attendance Pi RFID Scanner
   After=network.target

   [Service]
   Type=simple
   User=pi
   WorkingDirectory=/home/pi
   ExecStart=/usr/bin/python3 /home/pi/pi_client_rfid.py
   Restart=always
   RestartSec=10
   StandardOutput=journal
   StandardError=journal

   [Install]
   WantedBy=multi-user.target
   ```

4. Install and start the service:

   ```bash
   sudo mv pi_rfid_scanner.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable pi_rfid_scanner.service
   sudo systemctl start pi_rfid_scanner.service
   ```

## Step 4: Verify Installation

1. Check if the service is running:

   ```bash
   sudo systemctl status pi_rfid_scanner.service
   ```

2. View logs to ensure no errors:

   ```bash
   sudo journalctl -u pi_rfid_scanner.service -f
   ```

## Step 5: Test RFID Functionality

1. Place an RFID card near the reader
2. Check the logs to see if the card is detected
3. Verify that data is sent to your backend server

## Step 6: Configure Student RFID Tags

1. Register each student's RFID tag in the system
2. Map RFID tags to student IDs in the database
3. Test with a few students to ensure proper mapping

## Troubleshooting

### Common Issues and Solutions

1. **"No module named 'mfrc522'"**
   - Solution: Reinstall the library with `sudo pip3 install mfrc522`

2. **RFID cards not detected**
   - Check GPIO connections
   - Ensure the RFID reader is properly powered
   - Try different RFID cards

3. **Permission errors**
   - Run the script with sudo
   - Add your user to the gpio group: `sudo usermod -a -G gpio $USER`

4. **Service fails to start**
   - Check the service logs: `sudo journalctl -u pi_rfid_scanner.service`
   - Verify the script path in the service file
   - Ensure the script is executable

## Next Steps

1. **Teacher Training**
   - Train teachers on the RFID approval process
   - Establish guidelines for approving/rejecting requests

2. **Student Onboarding**
   - Distribute RFID cards to students
   - Register cards in the system
   - Educate students on proper RFID usage

3. **Monitoring**
   - Set up log monitoring
   - Create alerts for service failures
   - Regular system health checks

## Support

For additional help:
- Check the full RFID Implementation documentation
- Review system logs for detailed error messages
- Contact the development team for technical issues