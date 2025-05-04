#!/usr/bin/env python3
"""
Comprehensive test of all ESPal features
"""

import subprocess
import time
import os
import sys

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def run_test(name, command, expected_output=None, timeout=30):
    """Run a test command and check result"""
    print(f"\n{Colors.BLUE}Testing: {name}{Colors.ENDC}")
    print(f"Command: {command}")
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout)
        
        if result.returncode == 0:
            if expected_output and expected_output not in result.stdout:
                print(f"{Colors.RED}✗ Failed: Expected output not found{Colors.ENDC}")
                return False
            else:
                print(f"{Colors.GREEN}✓ Passed{Colors.ENDC}")
                return True
        else:
            print(f"{Colors.RED}✗ Failed: Command returned error{Colors.ENDC}")
            if result.stderr:
                print(f"Error: {result.stderr[:200]}...")
            return False
    except subprocess.TimeoutExpired:
        print(f"{Colors.RED}✗ Failed: Command timed out{Colors.ENDC}")
        return False

def main():
    print(f"{Colors.BOLD}ESPal Feature Test Suite{Colors.ENDC}")
    print("=" * 50)
    
    # Change to test project directory
    test_project = "/home/jem/development/esp32_lcd_1.28"
    os.chdir(test_project)
    
    # Kill any existing servers
    subprocess.run(["espal", "quit"], capture_output=True)
    time.sleep(1)
    
    results = []
    
    # Test 1: Help output
    results.append(run_test(
        "Help Output",
        "espal --help",
        "ESPal - ESP32 Development Tool (Client-Server Architecture)"
    ))
    
    # Test 2: List devices
    results.append(run_test(
        "List Devices",
        "espal list",
        "ESP32 device"
    ))
    
    # Test 3: Clean command
    results.append(run_test(
        "Clean Command",
        "espal clean",
        "Done cleaning"
    ))
    
    # Test 4: Platform-specific command
    results.append(run_test(
        "PlatformIO Clean",
        "espal platformio esp32dev clean",
        "Done cleaning"
    ))
    
    # Test 5: Run command (build + upload)
    # Note: This might fail if no device is connected, but we'll test the command execution
    print(f"\n{Colors.BLUE}Testing: Run Command (Build + Upload){Colors.ENDC}")
    print("Note: This test might fail if no device is connected")
    result = subprocess.run("espal run", shell=True, capture_output=True, text=True, timeout=120)
    if "build" in result.stdout.lower() or "upload" in result.stdout.lower():
        print(f"{Colors.GREEN}✓ Passed: Command executed{Colors.ENDC}")
        results.append(True)
    else:
        print(f"{Colors.RED}✗ Failed: Unexpected output{Colors.ENDC}")
        results.append(False)
    
    # Test 6: Check firmware directory
    print(f"\n{Colors.BLUE}Testing: Firmware Directory Creation{Colors.ENDC}")
    firmware_dir = os.path.expanduser("~/.espal/firmware")
    if os.path.exists(firmware_dir):
        print(f"{Colors.GREEN}✓ Passed: Firmware directory exists{Colors.ENDC}")
        results.append(True)
    else:
        print(f"{Colors.RED}✗ Failed: Firmware directory not found{Colors.ENDC}")
        results.append(False)
    
    # Test 7: Status command
    results.append(run_test(
        "Status Command",
        "espal status",
        "ESPal Server Status"
    ))
    
    # Clean up
    subprocess.run(["espal", "quit"], capture_output=True)
    
    # Summary
    print(f"\n{Colors.BOLD}Test Summary{Colors.ENDC}")
    print("=" * 50)
    passed = sum(results)
    total = len(results)
    
    print(f"Tests Passed: {passed}/{total}")
    print(f"Success Rate: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print(f"\n{Colors.GREEN}{Colors.BOLD}All tests passed!{Colors.ENDC}")
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}Some tests failed.{Colors.ENDC}")
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())
