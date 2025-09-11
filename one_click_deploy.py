#!/usr/bin/env python3
"""
One-Click Deployment Script for Smart Attendance System
Deploys your app to Railway (free hosting)
"""

import os
import subprocess
import json
import sys
import time

def run_command(command, description):
    """Run a shell command and return success status"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
            return True, result.stdout
        else:
            print(f"❌ {description} failed: {result.stderr}")
            return False, result.stderr
    except Exception as e:
        print(f"❌ {description} failed: {str(e)}")
        return False, str(e)

def check_prerequisites():
    """Check if required tools are installed"""
    print("🔍 Checking prerequisites...")
    
    # Check if git is installed
    success, _ = run_command("git --version", "Checking Git installation")
    if not success:
        print("❌ Git is required. Please install Git first.")
        return False
    
    # Check if npm is installed
    success, _ = run_command("npm --version", "Checking npm installation")
    if not success:
        print("❌ npm is required. Please install Node.js first.")
        return False
    
    return True

def install_railway():
    """Install Railway CLI"""
    print("📦 Installing Railway CLI...")
    success, _ = run_command("npm install -g @railway/cli", "Installing Railway CLI")
    return success

def deploy_to_railway():
    """Deploy to Railway"""
    print("🚀 Starting Railway deployment...")
    
    # Login to Railway
    print("🔐 Please login to Railway in the browser window that opens...")
    success, _ = run_command("railway login", "Railway login")
    if not success:
        return False
    
    # Initialize Railway project
    success, _ = run_command("railway init", "Initializing Railway project")
    if not success:
        return False
    
    # Set environment variables
    env_vars = {
        "ADMIN_EMAIL": "pruthvirajpedgaonkar039@gmail.com",
        "ADMIN_PASSWORD": "Pruthviraj@123",
        "BACKEND_HOST": "0.0.0.0",
        "PYTHONPATH": "/app/backend"
    }
    
    for key, value in env_vars.items():
        success, _ = run_command(f'railway variables set {key}="{value}"', f"Setting {key}")
        if not success:
            print(f"⚠️ Warning: Failed to set {key}")
    
    # Deploy the application
    success, output = run_command("railway up", "Deploying to Railway")
    if success:
        # Extract URL from output
        lines = output.split('\n')
        for line in lines:
            if 'https://' in line and 'railway.app' in line:
                url = line.strip()
                return True, url
        return True, "Deployment successful (URL not found in output)"
    
    return False, output

def create_procfile():
    """Create Procfile for Railway deployment"""
    procfile_content = "web: cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT"
    
    with open("Procfile", "w") as f:
        f.write(procfile_content)
    
    print("✅ Created Procfile for Railway")

def create_railway_config():
    """Create railway.json configuration"""
    config = {
        "build": {
            "builder": "NIXPACKS"
        },
        "deploy": {
            "startCommand": "cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT",
            "healthcheckPath": "/",
            "healthcheckTimeout": 300
        }
    }
    
    with open("railway.json", "w") as f:
        json.dump(config, f, indent=2)
    
    print("✅ Created railway.json configuration")

def update_gitignore():
    """Update .gitignore for deployment"""
    gitignore_additions = [
        "# Environment variables",
        ".env",
        "*.db",
        "__pycache__/",
        "*.pyc",
        "node_modules/",
        "dist/",
        "build/",
        ".DS_Store"
    ]
    
    with open(".gitignore", "a") as f:
        f.write("\n".join(gitignore_additions))
    
    print("✅ Updated .gitignore")

def main():
    print("🌟 Smart Attendance System - One-Click Web Deployment")
    print("=" * 55)
    print("This will deploy your app to Railway (free hosting)")
    print("Your admin access: pruthvirajpedgaonkar039@gmail.com")
    print("")
    
    # Check prerequisites
    if not check_prerequisites():
        print("❌ Prerequisites not met. Please install required tools.")
        return
    
    # Create necessary files
    create_procfile()
    create_railway_config()
    update_gitignore()
    
    # Initialize git repository if not exists
    if not os.path.exists(".git"):
        print("📁 Initializing Git repository...")
        run_command("git init", "Git init")
        run_command("git add .", "Git add files")
        run_command('git commit -m "Initial commit for deployment"', "Git commit")
    
    # Install Railway CLI
    railway_installed = False
    success, output = run_command("railway --version", "Checking Railway CLI")
    if not success:
        if install_railway():
            railway_installed = True
        else:
            print("❌ Failed to install Railway CLI")
            return
    else:
        railway_installed = True
    
    if railway_installed:
        print("✅ Railway CLI is ready")
        
        # Deploy to Railway
        print("\n🚀 Starting deployment process...")
        success, result = deploy_to_railway()
        
        if success:
            print("\n🎉 Deployment Successful!")
            print("=" * 50)
            print(f"🌐 Your Smart Attendance System is now live!")
            if isinstance(result, str) and 'https://' in result:
                print(f"🔗 URL: {result}")
            else:
                print("🔗 Check Railway dashboard for your URL")
            print(f"👤 Admin Email: pruthvirajpedgaonkar039@gmail.com")
            print(f"🔑 Admin Password: Pruthviraj@123")
            print("\n📊 To manage your deployment:")
            print("   - Visit: https://railway.app/dashboard")
            print("   - View logs: railway logs")
            print("   - Check status: railway status")
            print("\n🎯 Your website is now accessible worldwide!")
        else:
            print(f"\n❌ Deployment failed: {result}")
            print("\n🔧 Troubleshooting:")
            print("1. Make sure you're logged into Railway")
            print("2. Check your internet connection")
            print("3. Try running 'railway login' manually")
            print("4. Visit https://railway.app for help")

if __name__ == "__main__":
    main()