#!/usr/bin/env python3
"""
Test script for ESPal client-server architecture
"""

import subprocess
import time
import os
import sys

def run_command(cmd, timeout=30):
    """Run a command and return the result"""
    print(f"Running: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return result
    except subprocess.TimeoutExpired:
        print(f"Command timed out after {timeout} seconds")
        return None

def main():
    print("=== Testing ESPal Client-Server Architecture ===\n")
    
    espal_cs = "/home/jem/development/espal/espal-client-server.sh"
    test_project = "/home/jem/development/esp32_lcd_1.28"
    
    # Clean up any existing processes
    print("1. Cleaning up existing processes...")
    subprocess.run(["pkill", "-f", "espal"], stderr=subprocess.DEVNULL)
    time.sleep(1)
    
    # Test help output
    print("\n2. Testing help output...")
    result = run_command(f"{espal_cs} --help")
    if result and result.returncode == 0 and "ESPal - ESP32 Development Tool" in result.stdout:
        print("✓ Help command works")
    else:
        print("✗ Help command failed")
        if result:
            print(f"Error: {result.stderr}")
    
    # Test list command
    print("\n3. Testing device list...")
    result = run_command(f"{espal_cs} list")
    if result and result.returncode == 0:
        print("✓ List command works")
        print(f"Output: {result.stdout}")
    else:
        print("✗ List command failed")
        if result:
            print(f"Error: {result.stderr}")
    
    # Start server
    print("\n4. Starting server with monitor...")
    subprocess.Popen([espal_cs, "--project", test_project, "monitor"], 
                     stdout=subprocess.DEVNULL, 
                     stderr=subprocess.DEVNULL)
    time.sleep(3)
    
    # Check status
    print("\n5. Checking server status...")
    result = run_command(f"{espal_cs} status")
    if result and result.returncode == 0 and "ESPal Server Status" in result.stdout:
        print("✓ Server is running")
        print(result.stdout)
    else:
        print("✗ Server status check failed")
        if result:
            print(f"Error: {result.stderr}")
    
    # Test build command
    print("\n6. Testing build command...")
    result = run_command(f"{espal_cs} build", timeout=60)
    if result:
        if result.returncode == 0:
            print("✓ Build command sent successfully")
            # Wait for build to complete
            time.sleep(10)
        else:
            print("✗ Build command failed")
            print(f"Error: {result.stderr}")
    
    # Check logs
    print("\n7. Checking logs...")
    log_file = "/tmp/espal.log"
    if os.path.exists(log_file):
        print("✓ Log file exists")
        print("Last 20 lines of log:")
        run_command(f"tail -n 20 {log_file}")
    else:
        print("✗ Log file not found")
    
    # Quit server
    print("\n8. Quitting server...")
    result = run_command(f"{espal_cs} quit")
    if result and result.returncode == 0:
        print("✓ Server quit successfully")
    else:
        print("✗ Server quit failed")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    main()
