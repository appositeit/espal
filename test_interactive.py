#!/usr/bin/env python3
"""
Interactive test script for ESPal
"""

import os
import sys
import time
import subprocess

def main():
    print("=== ESPal Interactive Test ===")
    print("This script will help you test ESPal functionality interactively.")
    
    espal_script = "/home/jem/development/espal/ESPal/espal-cli.py"
    test_project = "/home/jem/development/esp32_lcd_1.28"
    
    while True:
        print("\nOptions:")
        print("1. Clean up existing processes")
        print("2. Start server with monitor")
        print("3. Check status")
        print("4. Run build")
        print("5. Run upload")
        print("6. List devices")
        print("7. View logs")
        print("8. Quit server")
        print("9. Exit this script")
        
        choice = input("\nEnter your choice (1-9): ")
        
        if choice == "1":
            print("\nCleaning up existing processes...")
            subprocess.run(["pkill", "-f", "espal"])
            time.sleep(1)
            print("Done.")
            
        elif choice == "2":
            print(f"\nStarting server with monitor for project: {test_project}")
            subprocess.Popen([sys.executable, espal_script, "--project", test_project, "monitor"])
            time.sleep(3)
            print("Server should be started. Check status to confirm.")
            
        elif choice == "3":
            print("\nChecking status...")
            result = subprocess.run([sys.executable, espal_script, "status"], capture_output=True, text=True)
            print(result.stdout)
            if result.stderr:
                print(f"Error: {result.stderr}")
                
        elif choice == "4":
            print("\nRunning build...")
            result = subprocess.run([sys.executable, espal_script, "build"], capture_output=True, text=True)
            print(result.stdout)
            if result.stderr:
                print(f"Error: {result.stderr}")
                
        elif choice == "5":
            print("\nRunning upload...")
            result = subprocess.run([sys.executable, espal_script, "upload"], capture_output=True, text=True)
            print(result.stdout)
            if result.stderr:
                print(f"Error: {result.stderr}")
                
        elif choice == "6":
            print("\nListing devices...")
            result = subprocess.run([sys.executable, espal_script, "list"], capture_output=True, text=True)
            print(result.stdout)
            if result.stderr:
                print(f"Error: {result.stderr}")
                
        elif choice == "7":
            print("\nViewing last 50 lines of log...")
            log_file = "/tmp/espal.log"
            if os.path.exists(log_file):
                subprocess.run(["tail", "-n", "50", log_file])
            else:
                print(f"Log file not found at: {log_file}")
                
        elif choice == "8":
            print("\nQuitting server...")
            result = subprocess.run([sys.executable, espal_script, "quit"], capture_output=True, text=True)
            print(result.stdout)
            if result.stderr:
                print(f"Error: {result.stderr}")
                
        elif choice == "9":
            print("\nExiting test script...")
            break
            
        else:
            print("\nInvalid choice. Please enter 1-9.")

if __name__ == "__main__":
    main()
