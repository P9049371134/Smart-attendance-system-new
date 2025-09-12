#!/usr/bin/env python3
"""
Troubleshooting script for Raspberry Pi Connection Features tab visibility issue
"""

import os
import subprocess
import time
import sys

def stop_services():
    """Stop all running services"""
    print("Stopping all services...")
    
    # Find and kill uvicorn processes
    try:
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        lines = result.stdout.split('\n')
        for line in lines:
            if 'uvicorn' in line and 'grep' not in line:
                pid = line.split()[1]
                subprocess.run(['kill', '-9', pid])
                print(f"Killed uvicorn process {pid}")
    except Exception as e:
        print(f"Error stopping uvicorn: {e}")
    
    # Find and kill vite processes
    try:
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        lines = result.stdout.split('\n')
        for line in lines:
            if 'vite' in line and 'grep' not in line:
                pid = line.split()[1]
                subprocess.run(['kill', '-9', pid])
                print(f"Killed vite process {pid}")
    except Exception as e:
        print(f"Error stopping vite: {e}")

def start_services():
    """Start backend and frontend services"""
    print("Starting backend service...")
    backend = subprocess.Popen([
        'python', '-m', 'uvicorn', 'app.main:app', 
        '--reload', '--host', '0.0.0.0', '--port', '8000'
    ], cwd='backend', stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    print("Starting frontend service...")
    time.sleep(3)  # Wait for backend to start
    
    frontend = subprocess.Popen([
        'npm', 'run', 'dev'
    ], cwd='frontend', stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    print("Services started successfully!")
    print("Backend PID:", backend.pid)
    print("Frontend PID:", frontend.pid)
    return backend, frontend

def main():
    print("🔧 Raspberry Pi Connection Features Tab Troubleshooter")
    print("=" * 50)
    
    # Stop services
    stop_services()
    time.sleep(2)
    
    # Start services
    backend, frontend = start_services()
    
    print("\n✅ Troubleshooting complete!")
    print("Please open your browser and navigate to: http://localhost:5173")
    print("Then log in and check if the 'Raspberry Pi Connection Features' tab is visible.")
    
    # Keep script running to show any errors
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping services...")
        backend.terminate()
        frontend.terminate()
        print("Services stopped.")

if __name__ == "__main__":
    main()