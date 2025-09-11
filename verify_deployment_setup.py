#!/usr/bin/env python3
"""
Verify Deployment Setup
Comprehensive verification of all deployment files and configuration
"""

import os
import sys
import json
from pathlib import Path

def check_file_content(filepath, description, required_content=None):
    """Check if a file exists and optionally contains required content"""
    if not os.path.exists(filepath):
        print(f"❌ {description} - MISSING")
        return False
    
    print(f"✅ {description}")
    
    if required_content:
        try:
            with open(filepath, 'r') as f:
                content = f.read()
                for item in required_content:
                    if item not in content:
                        print(f"   ⚠️  Missing content: {item}")
                        return False
            print(f"   ✅ Contains required content")
        except Exception as e:
            print(f"   ⚠️  Error reading file: {e}")
            return False
    
    return True

def check_render_config(filepath, description):
    """Check if render.yaml contains required environment variables"""
    try:
        with open(filepath, 'r') as f:
            content = json.load(f)
        
        service = content['services'][0]
        env_vars = service.get('envVars', [])
        
        required_vars = ['ADMIN_EMAIL', 'ADMIN_PASSWORD', 'PYTHONPATH']
        found_vars = [var['key'] for var in env_vars]
        
        missing_vars = [var for var in required_vars if var not in found_vars]
        if missing_vars:
            print(f"❌ {description} - Missing environment variables: {missing_vars}")
            return False
        
        print(f"✅ {description}")
        print(f"   ✅ All required environment variables present")
        return True
    except Exception as e:
        print(f"❌ {description} - Error checking config: {e}")
        return False

def check_requirements_content(filepath, description):
    """Check if requirements.txt contains required packages"""
    required_packages = [
        'fastapi',
        'uvicorn',
        'passlib',
        'python-multipart',
        'requests',
        'pydantic'
    ]
    
    return check_file_content(filepath, description, required_packages)

def check_git_repo():
    """Check if current directory is a proper git repository"""
    checks = [
        ('.git', 'Git directory'),
        ('.git/config', 'Git configuration'),
        ('.git/HEAD', 'Git HEAD reference')
    ]
    
    all_good = True
    for filepath, description in checks:
        if not os.path.exists(filepath):
            print(f"❌ {description} - MISSING")
            all_good = False
        else:
            print(f"✅ {description}")
    
    return all_good

def check_executable_scripts():
    """Check if deployment scripts are executable"""
    scripts = [
        'deploy_to_render.sh',
        'start_deployment.sh'
    ]
    
    all_good = True
    for script in scripts:
        if os.path.exists(script):
            # Check if executable
            if os.access(script, os.X_OK):
                print(f"✅ {script} - Executable")
            else:
                print(f"❌ {script} - NOT EXECUTABLE (run: chmod +x {script})")
                all_good = False
        else:
            print(f"❌ {script} - MISSING")
            all_good = False
    
    return all_good

def main():
    print("🔍 Smart Attendance System - Comprehensive Deployment Verification")
    print("=" * 65)
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    all_checks_passed = True
    
    # Check essential files
    print("\n📁 Checking essential deployment files...")
    files_to_check = [
        ('requirements.txt', 'Dependencies file', [
            'fastapi', 'uvicorn', 'passlib', 'python-multipart'
        ]),
        ('render.yaml', 'Render configuration'),
        ('backend/app/main.py', 'Backend application'),
        ('frontend/index.html', 'Frontend application'),
        ('.gitignore', 'Git ignore file'),
    ]
    
    for filepath, description, required_content in files_to_check:
        if not check_file_content(filepath, description, required_content):
            all_checks_passed = False
    
    # Check YAML configuration
    print("\n🔧 Checking Render configuration...")
    if not check_render_config('render.yaml', 'Render environment variables'):
        all_checks_passed = False
    
    # Check requirements
    print("\n📋 Checking Python dependencies...")
    if not check_requirements_content('requirements.txt', 'Required Python packages'):
        all_checks_passed = False
    
    # Check Git repository
    print("\n💾 Checking Git repository...")
    if not check_git_repo():
        all_checks_passed = False
    
    # Check executable scripts
    print("\n⚙️  Checking executable scripts...")
    if not check_executable_scripts():
        all_checks_passed = False
    
    # Check documentation files
    print("\n📚 Checking documentation files...")
    docs_to_check = [
        'FINAL_DEPLOYMENT_SUMMARY.md',
        'RENDER_DEPLOYMENT_STEP_BY_STEP.md',
        'SIMPLE_RENDER_DEPLOYMENT_GUIDE.md',
        'AUTOMATION_GUIDE.md',
        'DEPLOYMENT_QUICK_START.md'
    ]
    
    for doc in docs_to_check:
        if os.path.exists(doc):
            print(f"✅ {doc}")
        else:
            print(f"❌ {doc} - MISSING")
            all_checks_passed = False
    
    # Summary
    print("\n" + "=" * 65)
    if all_checks_passed:
        print("🎉 ALL CHECKS PASSED! Your system is ready for deployment!")
        print("\n🚀 To deploy:")
        print("   1. Run: ./start_deployment.sh")
        print("   2. Follow the interactive guide")
        print("   3. Your website will be live in 5-10 minutes!")
        return True
    else:
        print("⚠️  SOME CHECKS FAILED! Please fix the issues listed above.")
        print("\n📋 Recommended actions:")
        print("   1. Check missing files")
        print("   2. Ensure all scripts are executable (chmod +x)")
        print("   3. Verify Git repository is properly configured")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)