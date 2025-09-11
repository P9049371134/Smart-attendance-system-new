#!/usr/bin/env python3
"""
Show Exact Commands Needed for Deployment
"""

def main():
    print("=" * 60)
    print("📋 EXACT COMMANDS YOU NEED TO RUN")
    print("=" * 60)
    print("")
    
    print("🔧 PHASE 1: FIX GITHUB AUTHENTICATION")
    print("   1. Create Personal Access Token at:")
    print("      https://github.com/settings/tokens")
    print("")
    print("   2. Copy the token, then run:")
    print("      cd /Users/pruthviraj/smart-attendance")
    print("      python3 update_git_remote_with_token.py")
    print("      # Enter: username=pruthviraj, token=[your copied token]")
    print("")
    print("   3. Verify it works:")
    print("      git push origin main")
    print("      # Should complete without prompts")
    print("")
    
    print("🚀 PHASE 2: DEPLOY YOUR SYSTEM")
    print("   cd /Users/pruthviraj/smart-attendance")
    print("   ./launch_now.sh")
    print("")
    
    print("🍓 PHASE 3: SETUP RASPBERRY PI (after website is live)")
    print("   cd /Users/pruthviraj/smart-attendance")
    print("   ./transfer_to_pi.sh")
    print("")
    print("   Then SSH to your Pi and run:")
    print("   cd ~/smart-attendance")
    print("   sudo bash pi_setup_automation.sh")
    print("   sudo reboot")
    print("")
    
    print("⏰ TIMELINE:")
    print("   - Fix auth: 5 minutes")
    print("   - Deploy: 5-10 minutes")
    print("   - Setup Pi: 5 minutes")
    print("   - TOTAL: 15-20 minutes")
    print("")
    
    print("🔐 ADMIN CREDENTIALS:")
    print("   Email: pruthvirajpedgaonkar039@gmail.com")
    print("   Password: Pruthviraj@123")
    print("")
    
    print("=" * 60)
    print("🎯 START WITH PHASE 1:")
    print("   python3 update_git_remote_with_token.py")
    print("=" * 60)

if __name__ == "__main__":
    main()