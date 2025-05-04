#!/usr/bin/env python3
"""
Simple test of espal upload functionality
"""

import subprocess
import time
import sys

def main():
    print("[TEST] Starting simple espal test...")
    
    # 1. Check status
    print("\n[TEST] Checking espal_cs status...")
    result = subprocess.run(["espal_cs", "status"], capture_output=True, text=True)
    print(f"Status result: {result.returncode}")
    print(f"Stdout: {result.stdout}")
    print(f"Stderr: {result.stderr}")
    
    # 2. Try monitor
    print("\n[TEST] Starting monitor if needed...")
    if result.returncode != 0:
        print("Starting new server with monitor...")
        subprocess.Popen(["espal_cs", "monitor"])
        time.sleep(3)
        
        # Check status again
        result = subprocess.run(["espal_cs", "status"], capture_output=True, text=True)
        print(f"Status after starting: {result.returncode}")
        print(f"Stdout: {result.stdout}")
    
    # 3. Try upload
    print("\n[TEST] Attempting upload...")
    result = subprocess.run(["espal_cs", "upload"], capture_output=True, text=True)
    print(f"Upload result: {result.returncode}")
    print(f"Stdout: {result.stdout}")
    print(f"Stderr: {result.stderr}")
    
    print("\n[TEST] Test complete")

if __name__ == "__main__":
    main()
