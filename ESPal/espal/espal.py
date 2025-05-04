"""
Main ESPal module - integrates all components

This module provides:
- Main ESPal class that ties everything together
- Integration of device detection, monitoring, building
- Command-line interface
"""

import os
import sys
import time
import signal
import threading

from .device import DeviceDetector, list_esp_devices
from .monitor import InteractiveMonitor
from .builder import BuildRunner
from .configparser import detect_build_system


class ESPal:
    """
    Main ESPal class that integrates all components
    """
    
    def __init__(self, project_dir=None, device=None):
        """
        Initialize ESPal
        
        Args:
            project_dir: Project directory path, defaults to current directory
            device: Specific device path to use instead of auto-detection
        """
        self.project_dir = project_dir or os.getcwd()
        self.specific_device = device
        
        # Detect build system
        self.build_system, self.config = detect_build_system(self.project_dir)
        
        # Initialize components
        self.device_detector = DeviceDetector(
            callback=self._device_state_changed,
            specific_device=device
        )
        
        self.current_device = None
        self.monitor = None
        self.builder = BuildRunner(exit_callback=self._build_completed)
        
        # State tracking
        self.is_monitoring = False
        self.is_building = False
        self.reset_pending = False
        self.exit_requested = False
        
        # Signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, sig, frame):
        """
        Handle signals (e.g., Ctrl+C)
        """
        if sig in (signal.SIGINT, signal.SIGTERM):
            print("\nExiting...")
            self.exit_requested = True
            self.cleanup()
            sys.exit(0)
    
    def _device_state_changed(self, connected, device):
        """
        Handle device connection state changes
        
        Args:
            connected: Whether device is connected
            device: Device path
        """
        if connected:
            print(f"Device connected: {device}")
            
            # Check if this is a new device path for the same physical device
            if self.current_device != device:
                old_device = self.current_device
                self.current_device = device
                
                # If we were monitoring the old device, switch to the new one
                if self.is_monitoring and old_device:
                    print(f"Device path changed from {old_device} to {device}")
                    print("Reconnecting monitor to new device path...")
                    
                    # Remember current baudrate
                    current_baudrate = self.get_baudrate()
                    
                    # Stop current monitor
                    self.stop_monitor()
                    
                    # Start new monitor with the same baudrate
                    self.start_monitor(current_baudrate)
            else:
                self.current_device = device
            
            # Auto-restart monitoring if needed
            if self.reset_pending and not self.is_monitoring:
                print("Restarting monitor after reset...")
                self.reset_pending = False
                self.start_monitor()
        else:
            print(f"Device disconnected: {device}")
            if device == self.current_device:
                # Try to find if the device reconnected with a different path
                new_device = self.device_detector.find_device()
                
                if new_device and new_device != device:
                    # Device path changed, handle it
                    print(f"Device appears to have reconnected as {new_device}")
                    self.current_device = new_device
                    
                    # If we were monitoring, reconnect to the new path
                    if self.is_monitoring:
                        print("Reconnecting monitor to new device path...")
                        current_baudrate = self.get_baudrate()
                        self.stop_monitor()
                        self.start_monitor(current_baudrate)
                else:
                    # Device truly disconnected
                    self.current_device = None
                    
                    # Stop monitoring if running
                    if self.is_monitoring:
                        print("Stopping monitor due to device disconnect...")
                        self.stop_monitor()
                        # Mark as reset pending to restart later
                        self.reset_pending = True
    
    def _build_completed(self, exit_code):
        """
        Handle build completion
        
        Args:
            exit_code: Build exit code
        """
        self.is_building = False
        
        # If we stopped monitoring for a build/upload, restart it
        if self.reset_pending and not self.is_monitoring:
            # Wait a moment for device to reconnect if necessary
            time.sleep(1)
            self.reset_pending = False
            
            # Find device again
            if not self.current_device:
                self.current_device = self.device_detector.find_device()
            
            if self.current_device:
                self.start_monitor()
            else:
                print("Waiting for device to reconnect...")
                self.device_detector.start_monitoring()
    
    def detect_device(self):
        """
        Detect ESP32 device
        
        Returns:
            str: Device path if found, None otherwise
        """
        # First try specified device if any
        if self.specific_device and os.path.exists(self.specific_device):
            self.current_device = self.specific_device
            return self.specific_device
        
        # Then try to get from config if available
        if self.config:
            env = self.config.get_default_environment()
            if env:
                device_from_config = self.config.get_upload_port(env)
                if device_from_config and os.path.exists(device_from_config):
                    self.current_device = device_from_config
                    return device_from_config
        
        # Finally try auto-detection
        self.current_device = self.device_detector.find_device()
        return self.current_device
    
    def get_baudrate(self):
        """
        Get baudrate for the current device
        
        Returns:
            int: Baudrate value
        """
        if self.config:
            env = self.config.get_default_environment()
            if env:
                return self.config.get_baudrate(env)
        
        # Default baudrate
        return 115200
    
    def start_monitor(self, baudrate=None):
        """
        Start serial monitoring
        
        Args:
            baudrate: Serial baudrate, if None, auto-detect from config
            
        Returns:
            bool: True if successfully started, False otherwise
        """
        if self.is_monitoring:
            print("Already monitoring.")
            return True
        
        # Make sure we have a device
        if not self.current_device:
            if not self.detect_device():
                print("No device found to monitor.")
                return False
        
        # Use provided baudrate or get from config
        if baudrate is None:
            baudrate = self.get_baudrate()
        
        print(f"Starting monitor on {self.current_device} at {baudrate} baud")
        
        # Create and start the monitor
        self.monitor = InteractiveMonitor(
            self.current_device, 
            baudrate=baudrate,
            exit_callback=self._monitor_exited
        )
        
        # Register ESPal-specific commands
        self.monitor.register_command("build", self._cmd_build, "Build the project")
        self.monitor.register_command("upload", self._cmd_upload, "Upload firmware to the device")
        self.monitor.register_command("clean", self._cmd_clean, "Clean the project")
        self.monitor.register_command("reset", self._cmd_reset, "Reset the device")
        self.monitor.register_command("baudrate", self._cmd_baudrate, "Change monitor baudrate")
        self.monitor.register_command("quit", self._cmd_quit, "Cleanly exit ESPal")
        
        # Register shortcut for build (Ctrl+B)
        self.monitor.register_shortcut("^B", self._shortcut_ctrl_b, "Build the project")
        
        # Start monitoring
        if self.monitor.start():
            self.is_monitoring = True
            return True
        else:
            print("Failed to start monitor.")
            self.monitor = None
            return False
    
    def stop_monitor(self):
        """
        Stop serial monitoring
        
        Returns:
            bool: True if successfully stopped, False otherwise
        """
        if not self.is_monitoring or not self.monitor:
            return False
        
        self.monitor.stop()
        self.monitor = None
        self.is_monitoring = False
        return True
    
    def _monitor_exited(self):
        """
        Handle monitor exit
        """
        self.monitor = None
        self.is_monitoring = False
    
    def run_build_command(self, command_type, command=None):
        """
        Run a build-related command
        
        Args:
            command_type: Type of command (build, upload, clean)
            command: Command to run, if None, generate from build system
            
        Returns:
            bool: True if command started successfully
        """
        # Stop monitoring if running (will restart after build)
        was_monitoring = self.is_monitoring
        if was_monitoring:
            print("Pausing monitor for build...")
            self.stop_monitor()
            self.reset_pending = True
        
        if not command and self.build_system:
            # Generate command based on build system
            if self.build_system == "platformio":
                env = self.config.get_default_environment()
                env_arg = f"-e {env}" if env else ""
                
                # Try to find platformio in project-specific or global location
                project_pio = os.path.join(self.project_dir, "pio-env/bin/platformio")
                global_pio = "/home/jem/.platformio/penv/bin/platformio"
                
                if os.path.exists(project_pio):
                    pio_path = project_pio
                elif os.path.exists(global_pio):
                    pio_path = global_pio
                else:
                    # Try to find platformio in PATH
                    import shutil
                    pio_path = shutil.which("platformio")
                    if not pio_path:
                        print("Error: PlatformIO not found!")
                        return False
                
                if command_type == "build":
                    command = f"{pio_path} run {env_arg}"
                elif command_type == "upload":
                    command = f"{pio_path} run {env_arg} --target upload"
                elif command_type == "clean":
                    command = f"{pio_path} run {env_arg} --target clean"
            
            elif self.build_system == "arduino":
                if self.config:
                    board = self.config.get_default_environment()
                    if not board:
                        print("No board specified in Arduino config")
                        return False
                    
                    if command_type == "build":
                        command = f"arduino-cli compile --fqbn {board} ."
                    elif command_type == "upload":
                        port = self.current_device or ""
                        command = f"arduino-cli upload --fqbn {board} --port {port} ."
                    elif command_type == "clean":
                        command = f"arduino-cli compile --clean --fqbn {board} ."
            
            elif self.build_system == "espidf":
                if command_type == "build":
                    command = "idf.py build"
                elif command_type == "upload":
                    port = f"-p {self.current_device}" if self.current_device else ""
                    command = f"idf.py {port} flash"
                elif command_type == "clean":
                    command = "idf.py clean"
        
        if not command:
            print(f"No {command_type} command specified or build system detected")
            return False
        
        # Define output callback to display in console
        def output_callback(data, is_stderr=False):
            if is_stderr:
                sys.stderr.write(data)
            else:
                sys.stdout.write(data)
        
        # Run the command
        print(f"Running {command_type} command: {command}")
        
        if command_type == "build":
            result = self.builder.build(command, output_callback, cwd=self.project_dir)
        elif command_type == "upload":
            result = self.builder.upload(command, output_callback, cwd=self.project_dir)
        elif command_type == "clean":
            result = self.builder.clean(command, output_callback, cwd=self.project_dir)
        else:
            print(f"Unknown command type: {command_type}")
            return False
        
        if result:
            self.is_building = True
            return True
        else:
            print(f"Failed to start {command_type} command")
            
            # If we stopped monitoring, but failed to start build, restart it
            if was_monitoring and self.reset_pending:
                print("Restarting monitor...")
                self.reset_pending = False
                self.start_monitor()
            
            return False
    
    # Command handlers for interactive mode
    def _cmd_build(self, args):
        """Build command handler"""
        if self.is_building:
            print("A build is already in progress.")
            return
        
        command = args.strip() if args.strip() else None
        self.run_build_command("build", command)
    
    def _cmd_upload(self, args):
        """Upload command handler"""
        if self.is_building:
            print("A build is already in progress.")
            return
        
        command = args.strip() if args.strip() else None
        self.run_build_command("upload", command)
    
    def _cmd_clean(self, args):
        """Clean command handler"""
        if self.is_building:
            print("A build is already in progress.")
            return
        
        command = args.strip() if args.strip() else None
        self.run_build_command("clean", command)
    
    def _cmd_reset(self, args):
        """Reset device command handler"""
        if self.is_monitoring and self.monitor:
            print("Resetting device...")
            self.stop_monitor()
            self.reset_pending = True
            
            # Toggle DTR/RTS lines to reset ESP32
            import serial
            try:
                with serial.Serial(self.current_device, 115200, timeout=0.1) as ser:
                    ser.dtr = False
                    ser.rts = False
                    time.sleep(0.1)
                    ser.dtr = True
                    ser.rts = True
                    time.sleep(0.1)
                    ser.dtr = False
                    ser.rts = False
            except serial.SerialException:
                print("Failed to reset device via serial.")
    
    def _cmd_baudrate(self, args):
        """Change baudrate command handler"""
        if not args.strip():
            print(f"Current baudrate: {self.get_baudrate()}")
            return
        
        try:
            baudrate = int(args.strip())
            if baudrate <= 0:
                print("Baudrate must be a positive number.")
                return
            
            # Restart monitor with new baudrate
            if self.is_monitoring:
                print(f"Changing baudrate to {baudrate}...")
                self.stop_monitor()
                self.start_monitor(baudrate)
            else:
                print(f"Baudrate set to {baudrate} for next monitor start.")
        except ValueError:
            print("Invalid baudrate. Must be a number.")
    
    def _cmd_quit(self, args):
        """Quit ESPal cleanly"""
        print("Exiting ESPal...")
        self.exit_requested = True
        self.cleanup()
        # Exit the monitor mode
        if self.is_monitoring and self.monitor:
            self.stop_monitor()
        # Exit the program with code 0 (success)
        sys.exit(0)
    
    # Shortcut handlers for interactive mode
    def _shortcut_ctrl_b(self):
        """Ctrl+B shortcut handler"""
        if not self.is_building:
            print("\nBuilding project (Ctrl+B pressed)...")
            self.run_build_command("build")
    
    def cleanup(self):
        """Clean up resources"""
        # Stop monitoring
        if self.is_monitoring:
            self.stop_monitor()
        
        # Stop building
        if self.is_building:
            self.builder.terminate()
            self.is_building = False
        
        # Stop device detection
        self.device_detector.stop_monitoring()
    
    def wait_for_completion(self):
        """
        Wait for all operations to complete
        """
        try:
            while not self.exit_requested:
                if self.is_monitoring or self.is_building:
                    time.sleep(0.1)
                else:
                    break
        except KeyboardInterrupt:
            print("\nExiting...")
            self.cleanup()


def main():
    """Main entry point for command-line interface"""
    import argparse
    import os
    
    # Get base directory for logs
    espal_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log_dir = os.path.join(espal_dir, "logs")
    build_log_dir = os.path.join(log_dir, "build")
    monitor_log_dir = os.path.join(log_dir, "monitor")
    
    # Custom formatter for better help formatting
    class CustomFormatter(argparse.HelpFormatter):
        def _format_action_invocation(self, action):
            if not action.option_strings:
                return super()._format_action_invocation(action)
            parts = []
            if action.nargs == 0:
                parts.extend(action.option_strings)
            else:
                default = action.dest.upper()
                args_string = self._format_args(action, default)
                for option_string in action.option_strings:
                    parts.append('%s %s' % (option_string, args_string))
            return ', '.join(parts)
    
    # Use RawDescriptionHelpFormatter to preserve formatting in the epilog
    parser = argparse.ArgumentParser(
        description='ESPal - ESP32 Development Tool for fluid simulations and other projects',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  espal list                                      - List available ESP32 devices
  espal monitor                                   - Monitor the first available device
  espal -d /dev/ttyUSB0 monitor                   - Monitor a specific device
  espal -d /dev/ttyUSB0 -b 921600 monitor         - Monitor with specific baudrate
  espal build                                     - Build the current project
  espal run                                       - Build and upload to device
  espal platformio esp32dev build                 - Build using PlatformIO for esp32dev
  espal platformio esp32dev upload                - Upload using PlatformIO
  espal -p /path/to/project platformio esp32dev run - Build and upload to a specific project
  espal arduino esp32:esp32:esp32c3 build         - Build using Arduino CLI
  espal quit                                      - Terminate all ESPal instances

Log directories:
  Build logs:    /home/jem/development/espal/ESPal/logs/build
  Monitor logs:  /home/jem/development/espal/ESPal/logs/monitor
''')
    
    # Global options
    parser.add_argument('--device', '-d', help='Serial device path')
    parser.add_argument('--baudrate', '-b', type=int, help='Serial baudrate')
    parser.add_argument('--project', '-p', help='Project directory path')
    parser.add_argument('--help-all', action='store_true', help='Display detailed help information')
    
    # Command subparsers
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Monitor command
    monitor_parser = subparsers.add_parser('monitor', help='Start serial monitor')
    
    # Build command
    build_parser = subparsers.add_parser('build', help='Build the project')
    build_parser.add_argument('build_args', nargs='?', help='Build command to run')
    
    # Upload command
    upload_parser = subparsers.add_parser('upload', help='Upload firmware to the device')
    upload_parser.add_argument('upload_args', nargs='?', help='Upload command to run')
    
    # Run command (build + upload)
    run_parser = subparsers.add_parser('run', help='Build and upload')
    run_parser.add_argument('run_args', nargs='?', help='Run command to run')
    
    # Clean command
    clean_parser = subparsers.add_parser('clean', help='Clean the project')
    clean_parser.add_argument('clean_args', nargs='?', help='Clean command to run')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List available devices')
    
    # Quit command
    quit_parser = subparsers.add_parser('quit', help='Cleanly exit any running ESPal instances')
    
    # Build system commands
    platformio_parser = subparsers.add_parser('platformio', help='PlatformIO commands')
    platformio_parser.add_argument('environment', help='PlatformIO environment')
    platformio_parser.add_argument('platformio_command', help='PlatformIO command (build, upload, run, clean, monitor)')
    
    arduino_parser = subparsers.add_parser('arduino', help='Arduino commands')
    arduino_parser.add_argument('board', help='Arduino board')
    arduino_parser.add_argument('arduino_command', help='Arduino command (build, upload, clean, monitor)')
    
    espidf_parser = subparsers.add_parser('espidf', help='ESP-IDF commands')
    espidf_parser.add_argument('target', nargs='?', help='ESP-IDF target chip')
    espidf_parser.add_argument('espidf_command', help='ESP-IDF command (build, flash, monitor, clean)')
    
    args = parser.parse_args()
    
    # Display welcome and help if no command provided or help-all is set
    if args.command is None or args.help_all:
        print("\033[1m╔═══════════════════════════════════════════════════════╗\033[0m")
        print("\033[1m║              \033[92mESPal - ESP32 Development Tool\033[0m            \033[1m║\033[0m")
        print("\033[1m╚═══════════════════════════════════════════════════════╝\033[0m")
        print("\nAvailable commands:")
        print("  \033[1mmonitor\033[0m     - Start serial monitor")
        print("  \033[1mbuild\033[0m       - Build the project")
        print("  \033[1mupload\033[0m      - Upload firmware to the device")
        print("  \033[1mrun\033[0m         - Build and upload")
        print("  \033[1mclean\033[0m       - Clean the project")
        print("  \033[1mlist\033[0m        - List available ESP32 devices")
        print("  \033[1mquit\033[0m        - Cleanly exit any running ESPal instances")
        
        print("\nGlobal options:")
        print("  \033[1m--device, -d\033[0m    - Specify the serial device path")
        print("  \033[1m--baudrate, -b\033[0m  - Specify the serial baudrate")
        print("  \033[1m--project, -p\033[0m   - Specify the project directory")
        
        print("\nLog directories:")
        print(f"  Build logs:    \033[94m{build_log_dir}\033[0m")
        print(f"  Monitor logs:  \033[94m{monitor_log_dir}\033[0m")
        
        print("\nExamples:")
        print("  \033[93mespal list\033[0m                                      - List available ESP32 devices")
        print("  \033[93mespal monitor\033[0m                                   - Monitor the first available device")
        print("  \033[93mespal -d /dev/ttyUSB0 monitor\033[0m                   - Monitor a specific device")
        print("  \033[93mespal -d /dev/ttyUSB0 -b 921600 monitor\033[0m         - Monitor with specific baudrate")
        print("  \033[93mespal build\033[0m                                     - Build the current project")
        print("  \033[93mespal run\033[0m                                       - Build and upload to device")
        print("  \033[93mespal platformio esp32dev build\033[0m                 - Build using PlatformIO for esp32dev")
        print("  \033[93mespal platformio esp32dev upload\033[0m                - Upload using PlatformIO")
        print("  \033[93mespal -p /path/to/project platformio esp32dev run\033[0m - Build and upload to a specific project")
        print("  \033[93mespal arduino esp32:esp32:esp32c3 build\033[0m         - Build using Arduino CLI")
        print("  \033[93mespal quit\033[0m                                      - Terminate all ESPal instances")
        
        print("\nFor more detailed information, run: \033[93mespal --help\033[0m")
        return 0
    
    # Handle list command separately since it doesn't need an ESPal instance
    if args.command == 'list':
        devices = list_esp_devices()
        if not devices:
            print("No ESP32 devices found.")
        else:
            print(f"Found {len(devices)} ESP32 device(s):")
            for i, device in enumerate(devices):
                print(f"{i+1}. {device['device']} - {device['description']} ({device['vendor']})")
        return 0
    
    # Handle quit command separately 
    if args.command == 'quit':
        print("Terminating all running ESPal processes...")
        try:
            # Try to find and terminate any running ESPal processes
            import subprocess
            import os
            
            # Find PIDs of ESPal processes (simple approach)
            try:
                # Use pgrep to find processes with "espal" in their name
                result = subprocess.run(["pgrep", "-f", "espal"], 
                                       stdout=subprocess.PIPE, 
                                       stderr=subprocess.PIPE,
                                       text=True)
                
                if result.returncode == 0 and result.stdout.strip():
                    pids = result.stdout.strip().split('\n')
                    own_pid = os.getpid()
                    
                    # Terminate each process except our own
                    for pid_str in pids:
                        try:
                            pid = int(pid_str)
                            if pid != own_pid:  # Don't kill ourselves
                                print(f"Terminating ESPal process: {pid}")
                                os.kill(pid, signal.SIGTERM)
                        except (ValueError, ProcessLookupError):
                            pass
                    
                    print("All ESPal processes terminated.")
                else:
                    print("No running ESPal processes found.")
            except FileNotFoundError:
                print("Could not find pgrep. Please terminate ESPal processes manually.")
                
        except Exception as e:
            print(f"Error terminating processes: {e}")
        
        return 0
    
    # Create ESPal instance
    espal = ESPal(project_dir=args.project, device=args.device)
    
    try:
        # Execute requested command
        if args.command == 'monitor':
            # Start monitor
            if not espal.start_monitor(args.baudrate):
                return 1
            
            # Wait for monitor to exit
            espal.wait_for_completion()
        
        elif args.command == 'build':
            # Build project
            if not espal.run_build_command('build', args.build_args):
                return 1
            
            # Wait for build to complete
            while espal.is_building:
                time.sleep(0.1)
            
            return 0 if espal.builder.get_exit_code() == 0 else 1
        
        elif args.command == 'upload':
            # Upload firmware
            if not espal.run_build_command('upload', args.upload_args):
                return 1
            
            # Wait for upload to complete
            while espal.is_building:
                time.sleep(0.1)
            
            return 0 if espal.builder.get_exit_code() == 0 else 1
        
        elif args.command == 'run':
            # Build and upload
            # First build
            if not espal.run_build_command('build', args.run_args):
                return 1
            
            # Wait for build to complete
            while espal.is_building:
                time.sleep(0.1)
            
            # If build succeeded, upload
            if espal.builder.get_exit_code() == 0:
                if not espal.run_build_command('upload', args.run_args):
                    return 1
                
                # Wait for upload to complete
                while espal.is_building:
                    time.sleep(0.1)
                
                return 0 if espal.builder.get_exit_code() == 0 else 1
            else:
                return 1
        
        elif args.command == 'clean':
            # Clean project
            if not espal.run_build_command('clean', args.clean_args):
                return 1
            
            # Wait for clean to complete
            while espal.is_building:
                time.sleep(0.1)
            
            return 0 if espal.builder.get_exit_code() == 0 else 1
        
        elif args.command == 'platformio':
            # PlatformIO commands
            env = args.environment
            cmd = args.platformio_command
            
            if cmd == 'monitor':
                # Just start the monitor
                if not espal.start_monitor(args.baudrate):
                    return 1
                
                # Wait for monitor to exit
                espal.wait_for_completion()
            else:
                # Convert to standard commands
                command_map = {
                    'build': 'build',
                    'upload': 'upload',
                    'run': 'run',
                    'clean': 'clean'
                }
                
                if cmd not in command_map:
                    print(f"Unknown PlatformIO command: {cmd}")
                    return 1
                
                # Execute the command - find platformio in project-specific or global location
                project_pio = os.path.join(espal.project_dir, "pio-env/bin/platformio")
                global_pio = "/home/jem/.platformio/penv/bin/platformio"
                
                if os.path.exists(project_pio):
                    pio_path = project_pio
                elif os.path.exists(global_pio):
                    pio_path = global_pio
                else:
                    # Try to find platformio in PATH
                    import shutil
                    pio_path = shutil.which("platformio")
                    if not pio_path:
                        print("Error: PlatformIO not found!")
                        return 1
                
                command = f"{pio_path} run -e {env}"
                if cmd == 'build':
                    pass  # Default is build
                elif cmd == 'upload':
                    command += " --target upload"
                elif cmd == 'run':
                    command += " --target upload"
                elif cmd == 'clean':
                    command += " --target clean"
                
                if not espal.run_build_command(command_map[cmd], command):
                    return 1
                
                # Wait for command to complete
                while espal.is_building:
                    time.sleep(0.1)
                
                return 0 if espal.builder.get_exit_code() == 0 else 1
        
        elif args.command == 'arduino':
            # Arduino commands
            board = args.board
            cmd = args.arduino_command
            
            if cmd == 'monitor':
                # Just start the monitor
                if not espal.start_monitor(args.baudrate):
                    return 1
                
                # Wait for monitor to exit
                espal.wait_for_completion()
            else:
                # Convert to standard commands
                command_map = {
                    'build': 'build',
                    'upload': 'upload',
                    'clean': 'clean'
                }
                
                if cmd not in command_map:
                    print(f"Unknown Arduino command: {cmd}")
                    return 1
                
                # Execute the command
                if cmd == 'build':
                    command = f"arduino-cli compile --fqbn {board} ."
                elif cmd == 'upload':
                    port = args.device or espal.current_device or ""
                    port_arg = f"--port {port}" if port else ""
                    command = f"arduino-cli upload --fqbn {board} {port_arg} ."
                elif cmd == 'clean':
                    command = f"arduino-cli compile --clean --fqbn {board} ."
                
                if not espal.run_build_command(command_map[cmd], command):
                    return 1
                
                # Wait for command to complete
                while espal.is_building:
                    time.sleep(0.1)
                
                return 0 if espal.builder.get_exit_code() == 0 else 1
        
        elif args.command == 'espidf':
            # ESP-IDF commands
            target = args.target
            cmd = args.espidf_command
            
            if cmd == 'monitor':
                # Just start the monitor
                if not espal.start_monitor(args.baudrate):
                    return 1
                
                # Wait for monitor to exit
                espal.wait_for_completion()
            else:
                # Convert to standard commands
                command_map = {
                    'build': 'build',
                    'flash': 'upload',
                    'clean': 'clean'
                }
                
                if cmd not in command_map:
                    print(f"Unknown ESP-IDF command: {cmd}")
                    return 1
                
                # Execute the command
                command = "idf.py"
                if target:
                    command += f" -C {target}"
                
                if cmd == 'build':
                    command += " build"
                elif cmd == 'flash':
                    port = args.device or espal.current_device or ""
                    port_arg = f"-p {port}" if port else ""
                    command += f" {port_arg} flash"
                elif cmd == 'clean':
                    command += " clean"
                
                if not espal.run_build_command(command_map[cmd], command):
                    return 1
                
                # Wait for command to complete
                while espal.is_building:
                    time.sleep(0.1)
                
                return 0 if espal.builder.get_exit_code() == 0 else 1
        
        return 0
    
    except KeyboardInterrupt:
        print("\nExiting...")
        espal.cleanup()
        return 1
    
    finally:
        espal.cleanup()


if __name__ == "__main__":
    sys.exit(main())
