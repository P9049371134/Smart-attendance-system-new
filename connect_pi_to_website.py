#!/usr/bin/env python3
"""
Raspberry Pi to Website Connection Script
For Himanshu Dandekar's Smart Hybrid Attendance System

This script helps connect your Raspberry Pi to the website backend
using the Tailscale network configuration.
"""

import subprocess
import requests
import time
import json
from datetime import datetime

# Configuration based on your setup
YOUR_COMPUTER_IP = "100.104.166.12"  # Your Tailscale IP
BACKEND_URL = f"http://{YOUR_COMPUTER_IP}:8000"
PI_DEVICE_ID = "PI_HIMANSHU_MAIN"
PI_CLASSROOM_ID = "ROOM_A_101"
PI_API_KEY = "himanshu-pi-2024"

def check_tailscale_network():
    """Check Tailscale network connectivity"""
    print("🌐 Checking Tailscale Network...")
    
    try:
        # Get Tailscale IPs
        result = subprocess.run(['tailscale', 'ip', '-4'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Your computer Tailscale IP: {result.stdout.strip()}")
        else:
            print("❌ Tailscale not running on this computer")
            return False
            
        # Check for Pi devices on network
        result = subprocess.run(['tailscale', 'status'], capture_output=True, text=True)
        if result.returncode == 0:
            print("📡 Tailscale network devices:")
            lines = result.stdout.strip().split('\n')
            pi_found = False
            for line in lines:
                if 'raspberry' in line.lower() or 'pi' in line.lower():
                    print(f"  🍓 Found Pi: {line}")
                    pi_found = True
                else:
                    print(f"  📱 Device: {line}")
            
            if not pi_found:
                print("  ⚠️  No Raspberry Pi devices found on Tailscale network")
                print("  💡 Make sure Tailscale is installed and running on your Pi")
                
        return True
        
    except FileNotFoundError:
        print("❌ Tailscale not installed or not in PATH")
        return False
    except Exception as e:
        print(f"❌ Error checking Tailscale: {e}")
        return False

def test_backend_connection():
    """Test connection to the backend server"""
    print(f"\n🔧 Testing Backend Connection: {BACKEND_URL}")
    
    try:
        response = requests.get(f"{BACKEND_URL}/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend is running: {data.get('message', 'Smart Attendance System')}")
            print(f"   Version: {data.get('version', 'Unknown')}")
            return True
        else:
            print(f"❌ Backend error: HTTP {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to backend at {BACKEND_URL}")
        print("   Make sure the backend server is running:")
        print("   cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        return False
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False

def find_pi_devices():
    """Find available Raspberry Pi devices on the network"""
    print("\n🔍 Searching for Raspberry Pi devices...")
    
    # Common Pi IP ranges in Tailscale
    pi_ips = []
    
    try:
        # Get all Tailscale device IPs
        result = subprocess.run(['tailscale', 'status', '--json'], capture_output=True, text=True)
        if result.returncode == 0:
            status_data = json.loads(result.stdout)
            for peer_key, peer_data in status_data.get('Peer', {}).items():
                hostname = peer_data.get('HostName', '').lower()
                tailscale_ips = peer_data.get('TailscaleIPs', [])
                
                if 'raspberry' in hostname or 'pi' in hostname or 'rpi' in hostname:
                    for ip in tailscale_ips:
                        print(f"🍓 Found Pi: {hostname} at {ip}")
                        pi_ips.append(ip)
                        
        if not pi_ips:
            print("⚠️  No Raspberry Pi devices found on Tailscale network")
            print("   Make sure:")
            print("   1. Tailscale is installed on your Pi: curl -fsSL https://tailscale.com/install.sh | sh")
            print("   2. Pi is connected to Tailscale: sudo tailscale up")
            print("   3. Pi hostname contains 'raspberry' or 'pi'")
            
    except Exception as e:
        print(f"❌ Error searching for Pi devices: {e}")
        
    return pi_ips

def create_pi_connection_config(pi_ip=None):
    """Create connection configuration for the Pi"""
    print(f"\n📝 Creating Pi Connection Configuration...")
    
    if not pi_ip:
        print("ℹ️  No specific Pi IP provided, using configuration template")
        pi_ip = "YOUR_PI_TAILSCALE_IP"
    
    config = {
        "backend_url": BACKEND_URL,
        "device_id": PI_DEVICE_ID,
        "classroom_id": PI_CLASSROOM_ID,
        "api_key": PI_API_KEY,
        "pi_ip": pi_ip,
        "scan_interval": 30,
        "wifi_interface": "wlan0",
        "setup_instructions": [
            "1. Install Tailscale on Pi: curl -fsSL https://tailscale.com/install.sh | sh",
            "2. Connect Pi to Tailscale: sudo tailscale up",
            "3. Copy scanner files to Pi using the transfer script",
            "4. Run scanner with: sudo python3 pi_client_rfid.py"
        ]
    }
    
    # Save configuration
    with open('/Users/pruthviraj/smart-attendance/pi_connection_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✅ Configuration saved to: pi_connection_config.json")
    return config

def test_pi_connectivity(pi_ip):
    """Test connectivity to a specific Pi"""
    print(f"\n🔌 Testing Pi Connectivity: {pi_ip}")
    
    try:
        # Test ping
        result = subprocess.run(['ping', '-c', '3', pi_ip], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print(f"✅ Pi is reachable at {pi_ip}")
            
            # Test SSH connectivity (optional)
            print("🔑 Testing SSH connectivity...")
            ssh_result = subprocess.run(['ssh', '-o', 'ConnectTimeout=5', 
                                       '-o', 'BatchMode=yes', 
                                       f'pi@{pi_ip}', 'echo "SSH OK"'], 
                                      capture_output=True, text=True)
            
            if ssh_result.returncode == 0:
                print("✅ SSH connection successful")
                return True
            else:
                print("⚠️  SSH connection failed (this is normal if SSH keys aren't set up)")
                print("   You can still transfer files using the transfer scripts")
                return True
                
        else:
            print(f"❌ Pi not reachable at {pi_ip}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"❌ Ping timeout to {pi_ip}")
        return False
    except Exception as e:
        print(f"❌ Error testing Pi connectivity: {e}")
        return False

def generate_connection_commands(config):
    """Generate commands to connect Pi to website"""
    print(f"\n📋 Connection Commands for Your Raspberry Pi:")
    print("=" * 60)
    
    print("1️⃣ On your Raspberry Pi, install Tailscale:")
    print("   curl -fsSL https://tailscale.com/install.sh | sh")
    print("   sudo tailscale up")
    print()
    
    print("2️⃣ Transfer scanner files to Pi (run from this computer):")
    print("   cd /Users/pruthviraj/smart-attendance")
    print("   ./pi/transfer_to_pi.sh")
    print()
    
    print("3️⃣ On your Pi, update the scanner configuration:")
    print(f"   nano pi_client_rfid.py")
    print(f"   # Update BACKEND_URL to: {config['backend_url']}")
    print(f"   # Update DEVICE_ID to: {config['device_id']}")
    print(f"   # Update CLASSROOM_ID to: {config['classroom_id']}")
    print()
    
    print("4️⃣ Run the scanner on Pi:")
    print("   sudo python3 pi_client_rfid.py")
    print()
    
    print("5️⃣ Verify connection in your web dashboard:")
    print(f"   Open: http://localhost:5173")
    print("   Login as admin@test.com / password123")
    print("   Check Admin Dashboard → Device Management")

def main():
    """Main connection setup function"""
    print("🍓 Raspberry Pi to Website Connection Setup")
    print("For Himanshu Dandekar's Smart Attendance System")
    print("=" * 60)
    
    # Step 1: Check Tailscale network
    if not check_tailscale_network():
        print("\n❌ Tailscale network setup required")
        print("Please install Tailscale and ensure both devices are connected")
        return
    
    # Step 2: Test backend connection
    if not test_backend_connection():
        print("\n❌ Backend connection failed")
        print("Please start the backend server first")
        return
    
    # Step 3: Find Pi devices
    pi_ips = find_pi_devices()
    
    # Step 4: Create configuration
    pi_ip = pi_ips[0] if pi_ips else None
    config = create_pi_connection_config(pi_ip)
    
    # Step 5: Test Pi connectivity if found
    if pi_ip:
        test_pi_connectivity(pi_ip)
    
    # Step 6: Generate connection commands
    generate_connection_commands(config)
    
    print("\n🎉 Pi Connection Setup Complete!")
    print(f"📧 Configuration ready for: {config['device_id']}")
    print(f"🏫 Classroom: {config['classroom_id']}")
    print(f"🌐 Backend: {config['backend_url']}")

if __name__ == "__main__":
    main()