#!/usr/bin/env python3
"""
Focused test of espal_cs upload functionality
"""

import os
import subprocess
import time
import sys

def main():
    print("=== ESPAL-CS Upload Test ===")
    
    # Change to project directory
    project_dir = "/home/jem/development/esp32_lcd_1.28"
    os.chdir(project_dir)
    print(f"Working directory: {os.getcwd()}")
    
    # 1. Start the espal_cs server with monitor
    print("\n1. Starting espal_cs server...")
    server_process = subprocess.Popen(["espal_cs", "monitor"], 
                                      stdout=subprocess.PIPE, 
                                      stderr=subprocess.PIPE,
                                      text=True)
    
    # Give it time to start
    print("   Waiting for server to start...")
    time.sleep(3)
    
    # 2. Check server status
    print("\n2. Checking server status...")
    result = subprocess.run(["espal_cs", "status"], capture_output=True, text=True)
    print(f"   Status: {result.returncode}")
    print(f"   Output: {result.stdout.strip()}")
    if result.stderr:
        print(f"   Error: {result.stderr.strip()}")
    
    # 3. Try to upload
    print("\n3. Attempting upload...")
    result = subprocess.run(["espal_cs", "upload"], capture_output=True, text=True)
    print(f"   Upload result: {result.returncode}")
    print(f"   Output: {result.stdout.strip()}")
    if result.stderr:
        print(f"   Error: {result.stderr.strip()}")
    
    # 4. Wait a bit for upload to complete
    print("\n4. Waiting for upload to complete...")
    time.sleep(5)
    
    # 5. Check final status
    print("\n5. Final status check...")
    result = subprocess.run(["espal_cs", "status"], capture_output=True, text=True)
    print(f"   Status: {result.returncode}")
    print(f"   Output: {result.stdout.strip()}")
    
    # 6. Clean up - quit the server
    print("\n6. Cleaning up...")
    subprocess.run(["espal_cs", "quit"], capture_output=True)
    time.sleep(1)
    
    print("\nTest complete!")

if __name__ == "__main__":
    main()
