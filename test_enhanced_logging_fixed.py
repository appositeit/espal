#!/usr/bin/env python3
"""
Test the enhanced logging in espal
"""

import subprocess
import time
import os

def main():
    print("=== Testing Enhanced Logging ===")
    
    espal_cs = "/home/jem/bin/espal_cs"
    
    # Check if old server is running and kill it
    print("\n1. Cleaning up any existing processes...")
    subprocess.run(["pkill", "-f", "espal"], stderr=subprocess.DEVNULL)
    time.sleep(1)
    
    # Start fresh server
    print("\n2. Starting fresh server with monitor...")
    subprocess.Popen([espal_cs, "monitor"], 
                     stdout=subprocess.DEVNULL, 
                     stderr=subprocess.DEVNULL)
    time.sleep(3)
    
    # Check status
    print("\n3. Checking status...")
    result = subprocess.run([espal_cs, "status"], capture_output=True, text=True)
    print(result.stdout)
    
    # Try upload
    print("\n4. Attempting upload...")
    result = subprocess.run([espal_cs, "upload"], capture_output=True, text=True)
    print(f"Upload result: {result.returncode}")
    if result.stdout:
        print(f"Output: {result.stdout}")
    if result.stderr:
        print(f"Error: {result.stderr}")
    
    # Wait for upload to complete
    print("\n5. Waiting for upload to complete...")
    time.sleep(15)
    
    # Check final status
    print("\n6. Final status check...")
    result = subprocess.run([espal_cs, "status"], capture_output=True, text=True)
    print(result.stdout)
    
    # Check log file
    print("\n7. Checking log file...")
    log_file = "/tmp/espal.log"
    if os.path.exists(log_file):
        print(f"Log file exists at: {log_file}")
        print("\nLast 50 lines of log:")
        subprocess.run(["tail", "-n", "50", log_file])
    else:
        print(f"Log file not found at: {log_file}")
    
    # Clean up
    print("\n8. Cleaning up...")
    subprocess.run([espal_cs, "quit"], capture_output=True)
    
    print("\nTest complete!")

if __name__ == "__main__":
    main()
