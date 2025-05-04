#!/usr/bin/env python3
"""
Complete test suite for ESPal client-server architecture
"""

import subprocess
import time
import os
import sys
import json

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def run_command(cmd, timeout=30, capture_output=True):
    """Run a command and return result"""
    print(f"{Colors.BLUE}Running: {cmd}{Colors.ENDC}")
    try:
        if capture_output:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        else:
            result = subprocess.run(cmd, shell=True, timeout=timeout)
        return result
    except subprocess.TimeoutExpired:
        print(f"{Colors.FAIL}Command timed out after {timeout} seconds{Colors.ENDC}")
        return None

def test_step(name):
    """Print test step header"""
    print(f"\n{Colors.HEADER}=== {name} ==={Colors.ENDC}")

def test_result(passed, message):
    """Print test result"""
    if passed:
        print(f"{Colors.GREEN}✓ {message}{Colors.ENDC}")
    else:
        print(f"{Colors.FAIL}✗ {message}{Colors.ENDC}")

def main():
    print(f"{Colors.BOLD}ESPal Client-Server Test Suite{Colors.ENDC}")
    print(f"{Colors.BOLD}{'='*40}{Colors.ENDC}\n")
    
    test_project = "/home/jem/development/esp32_lcd_1.28"
    
    # Clean up
    test_step("Cleanup")
    run_command("espal quit")
    run_command("pkill -f espal", timeout=5)
    time.sleep(1)
    test_result(True, "Cleaned up existing processes")
    
    # Test help
    test_step("Help Command")
    result = run_command("espal --help")
    test_result(result and result.returncode == 0 and "Client-Server Architecture" in result.stdout,
                "Help command shows client-server info")
    
    # Test list devices
    test_step("List Devices")
    result = run_command("espal list")
    test_result(result and result.returncode == 0, "List command executed")
    if result and result.stdout:
        print(f"Found devices:\n{result.stdout}")
    
    # Start server with monitor
    test_step("Start Server with Monitor")
    proc = subprocess.Popen(f"espal --project {test_project} monitor", 
                           shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3)
    
    result = run_command("espal status")
    test_result(result and result.returncode == 0 and "ESPal Server Status" in result.stdout,
                "Server started successfully")
    
    if result and result.stdout:
        print(result.stdout)
    
    # Test build command
    test_step("Build Command")
    os.chdir(test_project)
    result = run_command("espal build", timeout=60)
    test_result(result and result.returncode == 0, "Build command sent to server")
    
    # Check if build is running
    time.sleep(2)
    result = run_command("espal status")
    if result and result.stdout:
        is_building = "Building: True" in result.stdout
        test_result(is_building or "Building: False" in result.stdout, 
                   "Build status reported correctly")
    
    # Wait for build to complete
    print("\nWaiting for build to complete...")
    for i in range(30):
        time.sleep(2)
        result = run_command("espal status", capture_output=True)
        if result and "Building: False" in result.stdout:
            break
    
    # Test upload (may fail if no device)
    test_step("Upload Command")
    result = run_command("espal upload", timeout=30)
    test_result(result is not None, "Upload command executed")
    
    # Test logging
    test_step("Log File Check")
    log_file = "/tmp/espal.log"
    log_exists = os.path.exists(log_file)
    test_result(log_exists, f"Log file exists at {log_file}")
    
    if log_exists:
        result = run_command(f"tail -n 20 {log_file}")
        if result and result.stdout:
            print(f"\nRecent log entries:\n{result.stdout}")
    
    # Server shutdown
    test_step("Server Shutdown")
    result = run_command("espal quit")
    test_result(result and result.returncode == 0, "Quit command executed")
    
    time.sleep(1)
    result = run_command("espal status")
    test_result(result is None or result.returncode != 0 or "not running" in str(result.stderr),
                "Server properly shut down")
    
    print(f"\n{Colors.BOLD}Test suite completed{Colors.ENDC}")

if __name__ == "__main__":
    main()
