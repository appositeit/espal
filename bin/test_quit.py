#!/usr/bin/env python3
"""
Test the quit command functionality
"""

import subprocess
import time

def main():
    print("=== Testing ESPal Quit Command ===")
    
    # Check if server is running
    print("\n1. Checking initial status...")
    result = subprocess.run(["espal_cs", "status"], capture_output=True, text=True)
    print(f"Status output: {result.stdout}")
    print(f"Status error: {result.stderr}")
    
    # Try to quit
    print("\n2. Sending quit command...")
    result = subprocess.run(["espal_cs", "quit"], capture_output=True, text=True)
    print(f"Quit output: {result.stdout}")
    print(f"Quit error: {result.stderr}")
    
    # Wait a bit
    time.sleep(2)
    
    # Check status again
    print("\n3. Checking final status...")
    result = subprocess.run(["espal_cs", "status"], capture_output=True, text=True)
    print(f"Final status output: {result.stdout}")
    print(f"Final status error: {result.stderr}")
    
    # Check for any espal processes
    print("\n4. Checking for espal processes...")
    result = subprocess.run(["ps", "aux"], capture_output=True, text=True)
    espal_processes = [line for line in result.stdout.split('\n') if 'espal' in line and 'grep' not in line]
    
    if espal_processes:
        print("Found espal processes:")
        for proc in espal_processes:
            print(proc)
    else:
        print("No espal processes found")

if __name__ == "__main__":
    main()
