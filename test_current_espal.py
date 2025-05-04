#!/usr/bin/env python3
"""
Test script for the currently installed ESPal version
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
    print("=== Testing Current ESPal Implementation ===\n")
    
    # Clean up any existing processes
    print("1. Cleaning up existing processes...")
    subprocess.run(["pkill", "-f", "espal"], stderr=subprocess.DEVNULL)
    time.sleep(1)
    
    # Test help output
    print("\n2. Testing help output...")
    result = run_command("espal --help")
    if result and result.returncode == 0 and "ESPal - ESP32 Development Tool" in result.stdout:
        print("✓ Help command works")
    else:
        print("✗ Help command failed")
    
    # Test list command
    print("\n3. Testing device list...")
    result = run_command("espal list")
    if result and result.returncode == 0:
        print("✓ List command works")
        print(f"Output: {result.stdout}")
    else:
        print("✗ List command failed")
    
    # Test monitor command
    print("\n4. Testing monitor command (will run for 5 seconds)...")
    proc = subprocess.Popen(["espal", "monitor"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(5)
    proc.terminate()
    time.sleep(1)
    
    # Get any output
    stdout, stderr = proc.communicate()
    if "Starting monitor" in stdout or "No device found" in stdout or stderr:
        print("✓ Monitor command started")
    else:
        print("✗ Monitor command failed to start")
    
    # Test build command with a specific project
    print("\n5. Testing build command...")
    test_project = "/home/jem/development/esp32_lcd_1.28"
    result = run_command(f"cd {test_project} && espal build", timeout=60)
    if result:
        if result.returncode == 0:
            print("✓ Build command completed successfully")
        else:
            print("⚠ Build command failed with error")
            print(f"Error: {result.stderr[:500]}...")
    else:
        print("✗ Build command timed out")
    
    # Test quit command
    print("\n6. Testing quit command...")
    result = run_command("espal quit")
    if result and result.returncode == 0:
        print("✓ Quit command works")
    else:
        print("✗ Quit command failed")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    main()
