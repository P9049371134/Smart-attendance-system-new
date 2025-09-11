#!/usr/bin/env python3
"""
Complete Deployment Guide
Step-by-step guide to deploy your Smart Attendance System
"""

def print_header():
    print("=" * 60)
    print("🚀 COMPLETE DEPLOYMENT GUIDE")
    print("   Smart Attendance System")
    print("=" * 60)
    print("")

def print_section(title):
    print(f"\n🎯 {title}")
    print("-" * 40)

def print_step(step, description):
    print(f"  {step}. {description}")

def print_success(message):
    print(f"  ✅ {message}")

def print_warning(message):
    print(f"  ⚠️  {message}")

def print_error(message):
    print(f"  ❌ {message}")

def main():
    print_header()
    
    print("Based on your GitHub authentication error, here's what to do:")
    
    print_section("PHASE 1: FIX GITHUB AUTHENTICATION")
    print_step("1", "Create Personal Access Token:")
    print("     a. Go to: https://github.com/settings/tokens")
    print("     b. Click 'Generate new token' (classic)")
    print("     c. Name: 'Smart Attendance Deployment'")
    print("     d. Set expiration: 'No expiration'")
    print("     e. Select scopes: repo, workflow, write:packages")
    print("     f. Click 'Generate token'")
    print("     g. COPY THE TOKEN (important!)")
    
    print_step("2", "Update Git Remote with Token:")
    print("     Run: python3 update_git_remote_with_token.py")
    print("     Or manually:")
    print("     git remote set-url origin https://pruthviraj:YOUR_TOKEN@github.com/pruthviraj/smart-attendance-system.git")
    
    print_step("3", "Verify Authentication:")
    print("     git push origin main")
    print("     (Should work without username/password prompts)")
    
    print_section("PHASE 2: DEPLOY TO RENDER.COM")
    print_step("1", "One-Click Deployment:")
    print("     cd /Users/pruthviraj/smart-attendance")
    print("     ./launch_now.sh")
    
    print_step("2", "Manual Deployment (Alternative):")
    print("     a. Go to: https://render.com")
    print("     b. Sign up/log in with GitHub")
    print("     c. Click 'New +' → 'Web Service'")
    print("     d. Select your repository")
    print("     e. Use these settings:")
    print("        - Build Command: pip install -r requirements.txt")
    print("        - Start Command: cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT")
    print("        - Environment Variables:")
    print("          * ADMIN_EMAIL = pruthvirajpedgaonkar039@gmail.com")
    print("          * ADMIN_PASSWORD = Pruthviraj@123")
    print("          * PYTHONPATH = /opt/render/project/src/backend")
    
    print_section("PHASE 3: SETUP RASPBERRY PI")
    print_step("1", "After Website is Live:")
    print("     a. Transfer files to Pi:")
    print("        cd /Users/pruthviraj/smart-attendance")
    print("        ./transfer_to_pi.sh")
    print("     b. SSH to Pi and run:")
    print("        cd ~/smart-attendance")
    print("        sudo bash pi_setup_automation.sh")
    print("     c. Reboot Pi:")
    print("        sudo reboot")
    
    print_section("TIMELINE")
    print("  Phase 1 (Auth Fix):     5 minutes")
    print("  Phase 2 (Deployment):   5-10 minutes")
    print("  Phase 3 (Pi Setup):     5 minutes")
    print("  TOTAL:                  15-20 minutes")
    
    print_section("ADMIN ACCESS")
    print("  Email:    pruthvirajpedgaonkar039@gmail.com")
    print("  Password: Pruthviraj@123")
    
    print_section("TROUBLESHOOTING")
    print("  Authentication Issues:")
    print("    - Create new Personal Access Token")
    print("    - Verify token scopes")
    print("    - Check complete token was copied")
    
    print("  Deployment Issues:")
    print("    - Check Render.com build logs")
    print("    - Verify environment variables")
    print("    - Ensure all files in GitHub repo")
    
    print("  Pi Connection Issues:")
    print("    - Check internet: ping google.com")
    print("    - Verify service: sudo systemctl status smart-attendance")
    print("    - View logs: sudo journalctl -u smart-attendance -f")
    
    print_section("SUCCESS INDICATORS")
    print("  Website Live When:")
    print("    ✅ Render shows 'Live' status")
    print("    ✅ URL loads in browser")
    print("    ✅ Admin login works")
    print("    ✅ Dashboard shows data")
    
    print("  Raspberry Pi Working When:")
    print("    ✅ Service shows 'active (running)'")
    print("    ✅ Logs show 'Detection sent: Success'")
    print("    ✅ Website shows live detections")
    print("    ✅ Auto-restarts after reboot")
    
    print_section("IMPORTANT DOCUMENTATION")
    print("  - GITHUB_FIX_COMPLETE_SOLUTION.md")
    print("  - YOUR_LAUNCH_INSTRUCTIONS.md")
    print("  - AUTOMATION_GUIDE.md")
    print("  - HOW_TO_DEPLOY_TO_RENDER_COM.md")
    
    print("\n" + "=" * 60)
    print("🚀 READY TO START?")
    print("   Begin with Phase 1:")
    print("   cd /Users/pruthviraj/smart-attendance")
    print("   python3 update_git_remote_with_token.py")
    print("\n   Your Smart Attendance System will be live in 15-20 minutes! 🎉")
    print("=" * 60)

if __name__ == "__main__":
    main()