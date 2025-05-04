#!/usr/bin/env python3
"""
Comprehensive test suite for ESPal
"""

import subprocess
import time
import os
import sys
import signal
import argparse
from datetime import datetime

class TestResult:
    """Test result container"""
    def __init__(self, name, passed, message="", output=""):
        self.name = name
        self.passed = passed
        self.message = message
        self.output = output

class ESPalTester:
    """ESPal comprehensive test runner"""
    
    def __init__(self, test_project=None, verbose=False):
        self.test_project = test_project or "/home/jem/development/esp32_lcd_1.28"
        self.verbose = verbose
        self.results = []
        
        # Use the wrapper script if available
        if os.path.exists("/home/jem/bin/espal"):
            self.espal_cmd = "espal"
        else:
            self.espal_cmd = sys.executable + " " + "/home/jem/development/espal/ESPal/espal-cli.py"
            
    def log(self, message, level="INFO"):
        """Log message with timestamp"""
        if level is None and not self.verbose:
            return
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
        
    def run_command(self, cmd_args, timeout=30, capture_output=True):
        """Run a command with timeout"""
        cmd = f"{self.espal_cmd} {' '.join(cmd_args)}"
        self.log(f"Running: {cmd}", "DEBUG" if self.verbose else None)
        
        try:
            if capture_output:
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
            else:
                result = subprocess.run(cmd, shell=True, timeout=timeout)
            
            if self.verbose and capture_output:
                if result.stdout:
                    self.log(f"STDOUT: {result.stdout}", "DEBUG")
                if result.stderr:
                    self.log(f"STDERR: {result.stderr}", "DEBUG")
            
            return result
        except subprocess.TimeoutExpired:
            self.log(f"Command timed out after {timeout} seconds", "ERROR")
            return None
            
    def cleanup_processes(self):
        """Kill any existing ESPal processes"""
        self.log("Cleaning up existing processes...")
        subprocess.run(["pkill", "-f", "espal"], stderr=subprocess.DEVNULL)
        time.sleep(1)
        
    def test_help_output(self):
        """Test help command output"""
        self.log("Testing help output...")
        
        result = self.run_command(["--help"])
        
        if result and result.returncode == 0 and "ESPal - ESP32 Development Tool" in result.stdout:
            self.results.append(TestResult("Help Output", True, "Help displayed correctly"))
        else:
            self.results.append(TestResult("Help Output", False, "Help command failed", 
                                           result.stdout if result else "Command timed out"))
            
    def test_list_devices(self):
        """Test device listing"""
        self.log("Testing device listing...")
        
        result = self.run_command(["list"])
        
        if result and result.returncode == 0:
            if "ESP32" in result.stdout or "No ESP32 devices found" in result.stdout:
                self.results.append(TestResult("List Devices", True, "Device listing works"))
            else:
                self.results.append(TestResult("List Devices", False, "Unexpected output", result.stdout))
        else:
            self.results.append(TestResult("List Devices", False, "List command failed", 
                                           result.stdout if result else "Command timed out"))
            
    def test_server_startup(self):
        """Test server startup and status"""
        self.log("Testing server startup...")
        
        # Start server in monitor mode
        cmd = f"{self.espal_cmd} --project {self.test_project} monitor"
        proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(3)
        
        # Check status
        result = self.run_command(["status"])
        
        if result and result.returncode == 0 and "ESPal Server Status" in result.stdout:
            self.results.append(TestResult("Server Startup", True, "Server started successfully"))
        else:
            self.results.append(TestResult("Server Startup", False, "Server startup failed", 
                                           result.stdout if result else "Command timed out"))
        
        # Clean up
        self.run_command(["quit"])
        time.sleep(1)
        
    def test_build_command(self):
        """Test build command"""
        self.log("Testing build command...")
        
        # Start server
        cmd = f"{self.espal_cmd} --project {self.test_project} monitor"
        subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(3)
        
        # Run build
        result = self.run_command(["build"], timeout=60)
        
        if result and result.returncode == 0:
            self.results.append(TestResult("Build Command", True, "Build completed successfully"))
        else:
            self.results.append(TestResult("Build Command", False, "Build failed", 
                                           result.stdout if result else "Command timed out"))
        
        # Clean up
        self.run_command(["quit"])
        time.sleep(1)
        
    def test_upload_command(self):
        """Test upload command"""
        self.log("Testing upload command...")
        
        # Start server
        cmd = f"{self.espal_cmd} --project {self.test_project} monitor"
        subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(3)
        
        # Run upload
        result = self.run_command(["upload"], timeout=60)
        
        if result:
            if result.returncode == 0:
                self.results.append(TestResult("Upload Command", True, "Upload completed successfully"))
            elif "No device found" in result.stdout or "No device found" in result.stderr:
                self.results.append(TestResult("Upload Command", True, 
                                               "Upload failed as expected (no device)", result.stdout))
            else:
                self.results.append(TestResult("Upload Command", False, "Upload failed unexpectedly", 
                                               result.stdout))
        else:
            self.results.append(TestResult("Upload Command", False, "Upload timed out"))
        
        # Clean up
        self.run_command(["quit"])
        time.sleep(1)
        
    def test_client_server_communication(self):
        """Test client-server communication"""
        self.log("Testing client-server communication...")
        
        # Start server
        cmd = f"{self.espal_cmd} --project {self.test_project} monitor"
        subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(3)
        
        # Test multiple status queries
        success_count = 0
        for i in range(3):
            result = self.run_command(["status"])
            if result and result.returncode == 0 and "ESPal Server Status" in result.stdout:
                success_count += 1
            time.sleep(1)
        
        if success_count == 3:
            self.results.append(TestResult("Client-Server Communication", True, 
                                          "All status queries successful"))
        else:
            self.results.append(TestResult("Client-Server Communication", False, 
                                          f"Only {success_count}/3 queries successful"))
        
        # Clean up
        self.run_command(["quit"])
        time.sleep(1)
        
    def test_logging(self):
        """Test logging functionality"""
        self.log("Testing logging functionality...")
        
        log_file = "/tmp/espal.log"
        
        # Remove old log file
        if os.path.exists(log_file):
            os.remove(log_file)
        
        # Start server
        cmd = f"{self.espal_cmd} --project {self.test_project} monitor"
        subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(3)
        
        # Run some commands to generate logs
        self.run_command(["status"])
        self.run_command(["build"], timeout=30)
        time.sleep(2)
        
        # Check log file
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                log_content = f.read()
            
            if "ESPal" in log_content and "INFO" in log_content:
                self.results.append(TestResult("Logging", True, "Log file created with proper content"))
            else:
                self.results.append(TestResult("Logging", False, "Log file exists but content is incorrect"))
        else:
            self.results.append(TestResult("Logging", False, "Log file not created"))
        
        # Clean up
        self.run_command(["quit"])
        time.sleep(1)
        
    def test_error_handling(self):
        """Test error handling"""
        self.log("Testing error handling...")
        
        # Test command without server running
        result = self.run_command(["status"])
        
        if result and result.returncode == 0 and "ESPal Server Status" in result.stdout:
            # Server started automatically
            self.results.append(TestResult("Error Handling - No Server", True, 
                                          "Server started automatically"))
        elif result and result.returncode != 0:
            self.results.append(TestResult("Error Handling - No Server", True, 
                                          "Error handled correctly", result.stderr))
        else:
            self.results.append(TestResult("Error Handling - No Server", False, 
                                          "Unexpected behavior"))
        
        # Clean up
        self.run_command(["quit"])
        time.sleep(1)
        
    def run_all_tests(self):
        """Run all tests"""
        self.log("Starting ESPal comprehensive test suite...")
        self.log(f"Test project: {self.test_project}")
        self.log(f"ESPal command: {self.espal_cmd}")
        
        # Clean up before starting
        self.cleanup_processes()
        
        # Run tests
        test_methods = [
            self.test_help_output,
            self.test_list_devices,
            self.test_server_startup,
            self.test_client_server_communication,
            self.test_build_command,
            self.test_upload_command,
            self.test_logging,
            self.test_error_handling
        ]
        
        for test_method in test_methods:
            try:
                test_method()
            except Exception as e:
                self.log(f"Test failed with exception: {e}", "ERROR")
                self.results.append(TestResult(test_method.__name__, False, f"Exception: {e}"))
        
        # Clean up after tests
        self.cleanup_processes()
        
        # Display results
        self.display_results()
        
    def display_results(self):
        """Display test results"""
        self.log("\n" + "="*60)
        self.log("TEST RESULTS")
        self.log("="*60)
        
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r.passed)
        
        for result in self.results:
            status = "PASS" if result.passed else "FAIL"
            self.log(f"{result.name:<30} [{status}]")
            if result.message:
                self.log(f"  Message: {result.message}")
            if not result.passed and result.output and self.verbose:
                self.log(f"  Output: {result.output[:200]}...")
        
        self.log("="*60)
        self.log(f"Total Tests: {total_tests}")
        self.log(f"Passed: {passed_tests}")
        self.log(f"Failed: {total_tests - passed_tests}")
        self.log(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        self.log("="*60)
        
        # Return exit code based on test results
        return 0 if passed_tests == total_tests else 1

def main():
    parser = argparse.ArgumentParser(description='ESPal Comprehensive Test Suite')
    parser.add_argument('--project', help='Test project directory', 
                        default="/home/jem/development/esp32_lcd_1.28")
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    tester = ESPalTester(test_project=args.project, verbose=args.verbose)
    exit_code = tester.run_all_tests()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
