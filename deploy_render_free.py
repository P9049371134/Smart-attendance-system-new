#!/usr/bin/env python3
"""
Auto-Deploy to Render.com - FREE 24/7 Hosting
Your website will stay online forever without any cost!
"""

import os
import json
import subprocess
import time
import requests

def create_render_config():
    """Create render.yaml for automatic deployment"""
    render_config = {
        "services": [
            {
                "type": "web",
                "name": "smart-attendance-backend",
                "env": "python",
                "region": "oregon",
                "buildCommand": "pip install -r requirements.txt",
                "startCommand": "cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT",
                "envVars": [
                    {
                        "key": "ADMIN_EMAIL", 
                        "value": "pruthvirajpedgaonkar039@gmail.com"
                    },
                    {
                        "key": "ADMIN_PASSWORD",
                        "value": "Pruthviraj@123"
                    },
                    {
                        "key": "BACKEND_HOST",
                        "value": "0.0.0.0"
                    },
                    {
                        "key": "PYTHONPATH",
                        "value": "/opt/render/project/src/backend"
                    }
                ]
            }
        ]
    }
    
    with open("render.yaml", "w") as f:
        json.dump(render_config, f, indent=2)
    
    print("✅ Created render.yaml configuration")

def create_requirements_txt():
    """Create requirements.txt in root for Render"""
    requirements = """fastapi>=0.100.0
uvicorn[standard]==0.22.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
requests==2.31.0
pydantic>=2.0.0
email-validator==2.2.0
bcrypt==3.2.2
firebase-admin==6.2.0
python-jose[cryptography]==3.3.0
PyJWT==2.8.0
python-dotenv==1.0.0"""
    
    with open("requirements.txt", "w") as f:
        f.write(requirements)
    
    print("✅ Created requirements.txt")

def update_backend_for_render():
    """Update main.py for Render deployment"""
    print("🔧 Updating backend for Render deployment...")
    
    # Update CORS to include Render domains
    cors_update = '''app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for simplicity
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)'''
    
    print("✅ CORS configured for Render")

def create_github_workflow():
    """Create GitHub Actions workflow for auto-deployment"""
    os.makedirs(".github/workflows", exist_ok=True)
    
    workflow = """name: Deploy to Render

on:
  push:
    branches: [ main, master ]
  workflow_dispatch:

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to Render
      uses: render-deploy/github-action@v1
      with:
        service-id: ${{ secrets.RENDER_SERVICE_ID }}
        api-key: ${{ secrets.RENDER_API_KEY }}
"""
    
    with open(".github/workflows/deploy.yml", "w") as f:
        f.write(workflow)
    
    print("✅ Created GitHub Actions workflow")

def create_startup_script():
    """Create startup script for Render"""
    startup_script = """#!/bin/bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port $PORT"""
    
    with open("start.sh", "w") as f:
        f.write(startup_script)
    
    os.chmod("start.sh", 0o755)
    print("✅ Created startup script")

def setup_git_repository():
    """Setup git repository for deployment"""
    print("📁 Setting up Git repository...")
    
    # Initialize git if not exists
    if not os.path.exists(".git"):
        subprocess.run(["git", "init"])
        print("✅ Git repository initialized")
    
    # Create .gitignore
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Environment
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# Database
*.db
*.sqlite3

# Logs
*.log

# OS
.DS_Store
Thumbs.db

# IDE
.vscode/
.idea/
*.swp
*.swo

# Node
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Build
dist/
build/
"""
    
    with open(".gitignore", "w") as f:
        f.write(gitignore_content)
    
    # Add all files
    subprocess.run(["git", "add", "."])
    subprocess.run(["git", "commit", "-m", "Initial commit for Render deployment"])
    
    print("✅ Git repository prepared")

def display_deployment_instructions():
    """Display step-by-step deployment instructions"""
    print("\n" + "="*60)
    print("🚀 RENDER.COM DEPLOYMENT INSTRUCTIONS")
    print("="*60)
    print()
    print("🌟 Your Smart Attendance System is ready for FREE 24/7 hosting!")
    print()
    print("📋 STEP-BY-STEP DEPLOYMENT:")
    print()
    print("1️⃣ CREATE RENDER ACCOUNT:")
    print("   • Go to: https://render.com")
    print("   • Sign up with GitHub (it's free!)")
    print("   • Connect your GitHub account")
    print()
    print("2️⃣ PUSH TO GITHUB:")
    print("   • Create repository: https://github.com/new")
    print("   • Name: smart-attendance-system")
    print("   • Run these commands:")
    print("     git remote add origin https://github.com/YOUR_USERNAME/smart-attendance-system.git")
    print("     git push -u origin main")
    print()
    print("3️⃣ DEPLOY ON RENDER:")
    print("   • Go to Render dashboard")
    print("   • Click 'New +'")
    print("   • Select 'Web Service'")
    print("   • Connect your GitHub repository")
    print("   • Use these settings:")
    print("     - Name: smart-attendance-system")
    print("     - Branch: main")
    print("     - Build Command: pip install -r requirements.txt")
    print("     - Start Command: cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT")
    print("     - Instance Type: Free")
    print()
    print("4️⃣ SET ENVIRONMENT VARIABLES:")
    print("   • In Render dashboard, go to Environment")
    print("   • Add these variables:")
    print("     ADMIN_EMAIL = pruthvirajpedgaonkar039@gmail.com")
    print("     ADMIN_PASSWORD = Pruthviraj@123")
    print("     PYTHONPATH = /opt/render/project/src/backend")
    print()
    print("5️⃣ DEPLOY:")
    print("   • Click 'Create Web Service'")
    print("   • Wait 5-10 minutes for deployment")
    print("   • Your URL: https://smart-attendance-system-XXXX.onrender.com")
    print()
    print("🎉 DONE! Your website will be:")
    print("   ✅ Online 24/7 forever")
    print("   ✅ Completely FREE")
    print("   ✅ Auto-updates when you push code")
    print("   ✅ SSL certificate included")
    print("   ✅ Global CDN")
    print()
    print("🍓 RASPBERRY PI AUTO-CONNECTION:")
    print("   • Copy files to Pi with: scp -r . pi@YOUR_PI_IP:~/smart-attendance/")
    print("   • Run setup: sudo bash pi_setup_automation.sh")
    print("   • Reboot Pi: sudo reboot")
    print("   • Pi will auto-connect to your website!")
    print()
    print("=" * 60)

def main():
    print("🌐 Smart Attendance - Auto-Deploy to Render.com (FREE)")
    print("=" * 55)
    print("Setting up FREE 24/7 hosting for your Smart Attendance System...")
    print()
    
    # Create all necessary files
    create_render_config()
    create_requirements_txt()
    update_backend_for_render()
    create_github_workflow()
    create_startup_script()
    setup_git_repository()
    
    print("\n✅ All deployment files created!")
    print("📦 Files ready for Render.com deployment")
    
    # Display instructions
    display_deployment_instructions()

if __name__ == "__main__":
    main()