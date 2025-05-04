#!/usr/bin/env python3
"""
Diagnose espal upload issue
"""

import os
import sys
import subprocess
import time

def check_pio_path():
    """Check PlatformIO paths"""
    print("\n=== Checking PlatformIO Paths ===")
    
    paths = [
        "/home/jem/development/esp32_lcd_1.28/pio-env/bin/platformio",
        "/home/jem/.platformio/penv/bin/platformio"
    ]
    
    for path in paths:
        exists = os.path.exists(path)
        print(f"{path}: {'EXISTS' if exists else 'NOT FOUND'}")
        if exists and os.access(path, os.X_OK):
            print(f"  - Executable: YES")
        elif exists:
            print(f"  - Executable: NO")
    
    # Check PATH
    result = subprocess.run(["which", "platformio"], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"platformio in PATH: {result.stdout.strip()}")
    else:
        print("platformio NOT in PATH")

def test_manual_upload():
    """Test manual platformio upload"""
    print("\n=== Testing Manual Upload ===")
    
    pio_path = "/home/jem/development/esp32_lcd_1.28/pio-env/bin/platformio"
    if not os.path.exists(pio_path):
        print(f"PlatformIO not found at: {pio_path}")
        return
    
    cmd = [pio_path, "run", "-e", "esp32dev", "--target", "upload"]
    print(f"Command: {' '.join(cmd)}")
    
    # Run it with direct output
    print("\nRunning manual upload...")
    try:
        process = subprocess.Popen(cmd, 
                                   cwd="/home/jem/development/esp32_lcd_1.28",
                                   stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT,
                                   text=True)
        
        # Print output as it comes
        for line in iter(process.stdout.readline, ''):
            print(line.rstrip())
        
        process.wait()
        print(f"\nExit code: {process.returncode}")
    except Exception as e:
        print(f"Error running upload: {e}")

def check_serial_port():
    """Check serial port status"""
    print("\n=== Checking Serial Port ===")
    
    port = "/dev/ttyACM1"
    if os.path.exists(port):
        print(f"{port}: EXISTS")
        # Check permissions
        import stat
        st = os.stat(port)
        mode = st.st_mode
        print(f"Permissions: {oct(mode)}")
        print(f"Owner: {st.st_uid}")
        print(f"Group: {st.st_gid}")
        
        # Try to open it briefly
        try:
            import serial
            ser = serial.Serial(port, 115200, timeout=0.1)
            ser.close()
            print("Port can be opened")
        except Exception as e:
            print(f"Error opening port: {e}")
    else:
        print(f"{port}: NOT FOUND")

def main():
    print("=== ESPal Upload Diagnostics ===")
    
    # Change to project directory
    os.chdir("/home/jem/development/esp32_lcd_1.28")
    print(f"Working directory: {os.getcwd()}")
    
    check_pio_path()
    check_serial_port()
    test_manual_upload()

if __name__ == "__main__":
    main()
