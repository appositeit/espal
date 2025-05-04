#!/usr/bin/env python3
"""
Debug script to test espal upload functionality
"""

import os
import sys
import time
import subprocess

def log(message):
    """Log with timestamp"""
    timestamp = time.strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")

def check_serial_port(port="/dev/ttyACM1"):
    """Check if serial port is accessible"""
    try:
        # Try to open the port briefly
        import serial
        with serial.Serial(port, 115200, timeout=0.1) as ser:
            log(f"✓ Port {port} is accessible")
            return True
    except Exception as e:
        log(f"✗ Port {port} error: {e}")
        return False

def run_command(cmd, description):
    """Run a command and return its success status"""
    log(f"Running: {description}")
    log(f"Command: {cmd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            log(f"✓ {description} succeeded")
            if result.stdout:
                log(f"Output: {result.stdout.strip()}")
            return True
        else:
            log(f"✗ {description} failed (exit code: {result.returncode})")
            if result.stderr:
                log(f"Error: {result.stderr.strip()}")
            return False
    except Exception as e:
        log(f"✗ Exception running {description}: {e}")
        return False

def main():
    """Main test sequence"""
    log("Starting espal upload test sequence")
    
    # Change to ESP32 project directory
    project_dir = "/home/jem/development/esp32_lcd_1.28"
    os.chdir(project_dir)
    log(f"Changed to project directory: {project_dir}")
    
    # 1. Check if serial port is initially accessible
    log("=== Phase 1: Initial Port Check ===")
    check_serial_port("/dev/ttyACM0")
    
    # 2. Start espal server
    log("\n=== Phase 2: Start ESPal Server ===")
    if not run_command("espal_cs status", "Check espal status"):
        log("Starting new espal server...")
        # Start server in background
        subprocess.Popen(["espal_cs", "monitor"], 
                        stdout=subprocess.DEVNULL, 
                        stderr=subprocess.DEVNULL)
        time.sleep(2)  # Wait for server to start
    
    # 3. Check server status
    log("\n=== Phase 3: Verify Server Status ===")
    run_command("espal_cs status", "Check espal server status")
    
    # 4. Check if port is still accessible (should be locked by monitor)
    log("\n=== Phase 4: Port Status with Monitor Running ===")
    check_serial_port("/dev/ttyACM0")
    
    # 5. Attempt upload
    log("\n=== Phase 5: Upload Test ===")
    time.sleep(1)
    
    # Try upload command
    if run_command("espal upload", "Execute upload command"):
        log("Upload command accepted by server")
        
        # Wait for upload to complete
        log("Waiting for upload to complete...")
        time.sleep(10)  # Give upload time to complete
        
        # Check final status
        run_command("espal status", "Check final status")
    else:
        log("Upload command failed")
    
    # 6. Final port check
    log("\n=== Phase 6: Final Port Check ===")
    time.sleep(2)
    check_serial_port("/dev/ttyACM0")
    
    log("\nTest sequence completed")

if __name__ == "__main__":
    main()
