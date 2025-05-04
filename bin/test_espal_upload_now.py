#!/usr/bin/env python3
"""
Test espal_cs upload while monitor is running
"""

import subprocess
import sys
import time

def main():
    print("=== Testing ESPal Upload ===")
    
    # Check status
    print("\n1. Checking server status...")
    result = subprocess.run(["espal_cs", "status"], capture_output=True, text=True)
    print(result.stdout)
    
    # Try upload
    print("\n2. Attempting upload...")
    result = subprocess.run(["espal_cs", "upload"], capture_output=True, text=True)
    if result.returncode == 0:
        print("Upload command sent successfully!")
        print(result.stdout)
    else:
        print(f"Upload failed with error code: {result.returncode}")
        if result.stderr:
            print(f"Error: {result.stderr}")
    
    # Wait for upload to complete
    print("\n3. Waiting for upload to complete...")
    time.sleep(10)
    
    # Check final status
    print("\n4. Final status check...")
    result = subprocess.run(["espal_cs", "status"], capture_output=True, text=True)
    print(result.stdout)

if __name__ == "__main__":
    main()
