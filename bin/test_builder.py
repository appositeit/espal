#!/usr/bin/env python3
"""
Test the builder module directly
"""

import sys
import os
import time

# Add the ESPal directory to Python path
sys.path.insert(0, '/home/jem/development/espal/ESPal')

from espal.builder import BuildRunner

def output_callback(data, is_stderr=False):
    """Print output as it comes"""
    if is_stderr:
        sys.stderr.write(data)
    else:
        sys.stdout.write(data)
    sys.stdout.flush()

def main():
    print("=== Testing Builder Module ===")
    
    # Create builder
    builder = BuildRunner()
    
    # Define the command
    pio_path = "/home/jem/development/esp32_lcd_1.28/pio-env/bin/platformio"
    command = f"{pio_path} run -e esp32dev --target upload"
    cwd = "/home/jem/development/esp32_lcd_1.28"
    
    print(f"Command: {command}")
    print(f"Working dir: {cwd}")
    print("\nStarting upload...")
    
    # Run the upload
    result = builder.upload(command, output_callback, cwd=cwd)
    
    if not result:
        print("Failed to start upload")
        return
    
    print("Upload started, waiting for completion...")
    
    # Wait for completion
    while builder.is_running():
        time.sleep(0.1)
    
    exit_code = builder.get_exit_code()
    print(f"\nUpload completed with exit code: {exit_code}")

if __name__ == "__main__":
    main()
