#!/usr/bin/env python3
"""
Test ESPal installation and basic functionality
"""

import subprocess
import os
import sys

def run_command(cmd):
    """Run a command and return result"""
    result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    return result

def main():
    print("=== ESPal Installation Test ===\n")
    
    # Check if espal is in PATH
    print("1. Checking if 'espal' is in PATH...")
    result = run_command("which espal")
    if result.returncode == 0:
        print(f"✓ Found espal at: {result.stdout.strip()}")
    else:
        print("✗ 'espal' not found in PATH")
    
    # Check symbolic links
    print("\n2. Checking symbolic links...")
    links = [
        ("/home/jem/bin/espal", "/home/jem/development/espal/ESPal/espal-cli.py"),
        ("/home/jem/bin/espal-cli", "/home/jem/development/espal/ESPal/espal-cli.py")
    ]
    
    for link, target in links:
        if os.path.islink(link):
            actual_target = os.readlink(link)
            if actual_target == target:
                print(f"✓ {link} -> {target}")
            else:
                print(f"⚠ {link} -> {actual_target} (expected {target})")
        else:
            print(f"✗ {link} not found or not a symlink")
    
    # Check if espal can be run
    print("\n3. Testing espal execution...")
    result = run_command("espal --help")
    if result.returncode == 0 and "ESPal" in result.stdout:
        print("✓ 'espal --help' executes successfully")
    else:
        print("✗ 'espal --help' failed")
        if result.stderr:
            print(f"Error: {result.stderr}")
    
    # Check Python path
    print("\n4. Checking Python environment...")
    result = run_command("python3 -c 'import sys; print(sys.version)'")
    if result.returncode == 0:
        print(f"✓ Python version: {result.stdout.strip()}")
    else:
        print("✗ Failed to get Python version")
    
    # Try to import espal module
    print("\n5. Testing espal module import...")
    test_import = """
import sys
sys.path.insert(0, '/home/jem/development/espal/ESPal')
try:
    from espal import espal_fixed_with_logging
    print('✓ Successfully imported espal module')
except ImportError as e:
    print(f'✗ Failed to import espal module: {e}')
"""
    result = run_command(f"python3 -c \"{test_import}\"")
    print(result.stdout.strip())
    
    # Check permissions
    print("\n6. Checking file permissions...")
    files_to_check = [
        "/home/jem/development/espal/ESPal/espal-cli.py",
        "/home/jem/development/espal/ESPal/espal/espal_fixed_with_logging.py"
    ]
    
    for file in files_to_check:
        if os.path.exists(file):
            if os.access(file, os.X_OK):
                print(f"✓ {file} is executable")
            else:
                print(f"⚠ {file} is not executable")
        else:
            print(f"✗ {file} not found")
    
    print("\n=== Installation Test Complete ===")

if __name__ == "__main__":
    main()
