#!/usr/bin/python3
"""
ESPal fixed implementation with client-server architecture and enhanced logging
"""

import os
import sys
import time
import signal
import threading
import socket
import json
import tempfile
import atexit
import logging
import datetime

# Set up logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler('/tmp/espal.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger('ESPal')

# Define constants for IPC
SOCKET_PATH = os.path.join(tempfile.gettempdir(), "espal_socket")
LOCK_FILE = os.path.join(tempfile.gettempdir(), "espal.lock")
CMD_TIMEOUT = 30  # Seconds to wait for a command to complete

# Import required modules
from .device import DeviceDetector, list_esp_devices
from .monitor import InteractiveMonitor
from .builder import BuildRunner
from .configparser import detect_build_system
from .firmware_manager import FirmwareManager

# Forward declarations
class ESPalServer:
    """
    Server component for handling IPC between ESPal instances
    """
    def __init__(self, espal_instance):
        self.espal = espal_instance
        self.socket = None
        self.server_thread = None
        self.running = False
        self.logger = logging.getLogger('ESPalServer')

    def start(self):
        """Start the server thread"""
        self.logger.info("Starting ESPal server...")
        
        # Remove socket file if it exists
        if os.path.exists(SOCKET_PATH):
            try:
                os.unlink(SOCKET_PATH)
                self.logger.debug(f"Removed existing socket file: {SOCKET_PATH}")
            except OSError as e:
                self.logger.error(f"Failed to remove socket file: {e}")

        # Create, bind and listen
        self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.socket.bind(SOCKET_PATH)
        self.socket.listen(5)
        self.socket.settimeout(1)  # 1 second timeout for accept()

        # Set file permissions to allow all users to connect
        os.chmod(SOCKET_PATH, 0o777)

        # Create lock file with PID
        with open(LOCK_FILE, 'w') as f:
            f.write(str(os.getpid()))
        self.logger.debug(f"Created lock file with PID: {os.getpid()}")

        # Register cleanup on exit
        atexit.register(self.cleanup)

        # Start server thread
        self.running = True
        self.server_thread = threading.Thread(target=self._server_loop)
        self.server_thread.daemon = True
        self.server_thread.start()

        self.logger.info(f"ESPal server started (PID: {os.getpid()})")
        print(f"ESPal server started (PID: {os.getpid()})")
        return True

    def _server_loop(self):
        """Main server loop"""
        self.logger.debug("Server loop started")
        
        while self.running:
            try:
                # Accept connection with timeout
                client, _ = self.socket.accept()
                client.settimeout(5)  # 5 second timeout for receive/send
                self.logger.debug("Client connected")

                # Handle client
                try:
                    # Receive command
                    data = client.recv(4096).decode('utf-8')
                    if not data:
                        self.logger.debug("Empty data received from client")
                        continue

                    # Parse command
                    try:
                        command = json.loads(data)
                        self.logger.info(f"Received command: {command}")
                        result = self._handle_command(command)

                        # Send response
                        response = json.dumps(result).encode('utf-8')
                        client.send(response)
                        self.logger.debug(f"Sent response: {result}")
                    except json.JSONDecodeError as e:
                        self.logger.error(f"Failed to parse command: {e}")
                        client.send(json.dumps({
                            'success': False,
                            'error': 'Invalid command format'
                        }).encode('utf-8'))
                except Exception as e:
                    self.logger.error(f"Error handling client: {e}", exc_info=True)
                    # Send error response
                    try:
                        client.send(json.dumps({
                            'success': False,
                            'error': str(e)
                        }).encode('utf-8'))
                    except:
                        pass
                finally:
                    # Close client connection
                    try:
                        client.close()
                        self.logger.debug("Client connection closed")
                    except:
                        pass
            except socket.timeout:
                # This is normal, just continue
                pass
            except Exception as e:
                if self.running:
                    self.logger.error(f"Server error: {e}", exc_info=True)
                    time.sleep(1)  # Add delay to prevent CPU spinning

    def _handle_command(self, command):
        """Handle a command from a client"""
        cmd_type = command.get('type')
        self.logger.info(f"Handling command type: {cmd_type}")

        if cmd_type == 'ping':
            # Simple ping to check if server is running
            return {'success': True, 'message': 'ESPal server is running'}

        elif cmd_type == 'build':
            # Build the project
            if self.espal.is_building:
                self.logger.warning("Build already in progress")
                return {'success': False, 'error': 'A build is already in progress'}

            build_args = command.get('args', None)
            self.logger.info(f"Starting build with args: {build_args}")
            result = self.espal.run_build_command('build', build_args)

            if result:
                return {'success': True, 'message': 'Build started', 'cmd_id': 'build'}
            else:
                return {'success': False, 'error': 'Failed to start build'}

        elif cmd_type == 'upload':
            # Upload firmware
            if self.espal.is_building:
                self.logger.warning("Build/upload already in progress")
                return {'success': False, 'error': 'A build is already in progress'}

            upload_args = command.get('args', None)
            self.logger.info(f"Starting upload with args: {upload_args}")
            result = self.espal.run_build_command('upload', upload_args)

            if result:
                timestamp = datetime.datetime.now().strftime('%Y/%m/%d %H:%M')
                return {
                    'success': True, 
                    'message': f'Upload started at {timestamp}', 
                    'cmd_id': 'upload',
                    'timestamp': timestamp
                }
            else:
                return {'success': False, 'error': 'Failed to start upload'}

        elif cmd_type == 'status':
            # Get status information
            status = {
                'is_building': self.espal.is_building,
                'is_monitoring': self.espal.is_monitoring,
                'current_device': self.espal.current_device or '',
                'reset_pending': self.espal.reset_pending,
                'project_dir': self.espal.project_dir,
                'build_system': self.espal.build_system or '',
                'pid': os.getpid()
            }
            self.logger.debug(f"Status: {status}")
            return {'success': True, 'status': status}

        elif cmd_type == 'quit':
            # Quit the server
            self.logger.info("Quit command received")
            threading.Thread(target=self._delayed_shutdown).start()
            return {'success': True, 'message': 'ESPal server shutting down'}

        elif cmd_type == 'run':
            # Run command - build then upload
            if self.espal.is_building:
                self.logger.warning("Build/upload already in progress")
                return {'success': False, 'error': 'A build or upload is already in progress'}
            
            run_args = command.get('args', None)
            self.logger.info(f"Starting run (build+upload) with args: {run_args}")
            
            # First execute build
            result = self.espal.run_build_command('build', run_args)
            if not result:
                return {'success': False, 'error': 'Failed to start build'}
            
            # Set up a delayed upload after build completes
            def check_and_upload():
                import time
                # Wait for build to complete
                while self.espal.is_building:
                    time.sleep(1)
                
                # Check if build was successful
                if self.espal.builder.get_exit_code() == 0:
                    self.logger.info("Build successful, starting upload...")
                    self.espal.run_build_command('upload', run_args)
                else:
                    self.logger.error("Build failed, skipping upload")
            
            upload_thread = threading.Thread(target=check_and_upload)
            upload_thread.daemon = True
            upload_thread.start()
            
            timestamp = datetime.datetime.now().strftime('%Y/%m/%d %H:%M')
            return {
                'success': True, 
                'message': f'Run command started at {timestamp} (build then upload)', 
                'cmd_id': 'run',
                'timestamp': timestamp
            }
        
        elif cmd_type == 'clean':
            # Clean command
            if self.espal.is_building:
                self.logger.warning("Build already in progress")
                return {'success': False, 'error': 'A build is already in progress'}
            
            clean_args = command.get('args', None)
            self.logger.info(f"Starting clean with args: {clean_args}")
            result = self.espal.run_build_command('clean', clean_args)
            
            if result:
                return {'success': True, 'message': 'Clean started', 'cmd_id': 'clean'}
            else:
                return {'success': False, 'error': 'Failed to start clean'}

        else:
            self.logger.warning(f"Unknown command type: {cmd_type}")
            return {'success': False, 'error': f'Unknown command type: {cmd_type}'}

    def _delayed_shutdown(self):
        """Shut down the server after a short delay to allow the response to be sent"""
        self.logger.info("Delayed shutdown initiated")
        time.sleep(0.5)
        self.stop()
        os._exit(0)  # Force exit

    def stop(self):
        """Stop the server"""
        if not self.running:
            return

        self.logger.info("Stopping server...")
        self.running = False

        # Close socket
        if self.socket:
            try:
                self.socket.close()
                self.logger.debug("Socket closed")
            except:
                pass

        # Wait for server thread to exit
        if self.server_thread and self.server_thread.is_alive():
            self.server_thread.join(2)  # Wait up to 2 seconds
            self.logger.debug("Server thread stopped")

        # Clean up
        self.cleanup()

    def cleanup(self):
        """Clean up resources"""
        self.logger.info("Cleaning up server resources")
        
        # Remove socket file
        if os.path.exists(SOCKET_PATH):
            try:
                os.unlink(SOCKET_PATH)
                self.logger.debug(f"Removed socket file: {SOCKET_PATH}")
            except:
                pass

        # Remove lock file
        if os.path.exists(LOCK_FILE):
            try:
                os.unlink(LOCK_FILE)
                self.logger.debug(f"Removed lock file: {LOCK_FILE}")
            except:
                pass

class ESPalClient:
    """
    Client component for sending commands to an existing ESPal instance
    """
    logger = logging.getLogger('ESPalClient')
    
    @staticmethod
    def is_server_running():
        """Check if an ESPal server is running"""
        # Check if lock file exists
        if not os.path.exists(LOCK_FILE):
            return False
        
        # Check if process is still running
        try:
            with open(LOCK_FILE, 'r') as f:
                pid = int(f.read().strip())
                
            # Check if PID exists
            try:
                # Check if the process exists by sending signal 0
                os.kill(pid, 0)
                
                # Try to connect to the socket to verify it's responsive
                try:
                    result = ESPalClient.send_command({'type': 'ping'})
                    return result.get('success', False)
                except:
                    # Clean up stale lock file and socket
                    if os.path.exists(SOCKET_PATH):
                        try:
                            os.unlink(SOCKET_PATH)
                        except:
                            pass
                    if os.path.exists(LOCK_FILE):
                        try:
                            os.unlink(LOCK_FILE)
                        except:
                            pass
                    return False
            except OSError:
                # Process doesn't exist
                # Clean up stale lock file
                try:
                    os.unlink(LOCK_FILE)
                except:
                    pass
                return False
        except:
            # Error reading lock file
            return False

    @staticmethod
    def send_command(command):
        """Send a command to the ESPal server"""
        ESPalClient.logger.debug(f"Sending command: {command}")
        
        if not os.path.exists(SOCKET_PATH):
            raise ConnectionError("ESPal server not running or socket not available")

        # Create socket and connect
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.settimeout(CMD_TIMEOUT)

        try:
            client.connect(SOCKET_PATH)
            ESPalClient.logger.debug("Connected to server socket")

            # Send command
            cmd_data = json.dumps(command).encode('utf-8')
            client.send(cmd_data)
            ESPalClient.logger.debug(f"Sent command data: {len(cmd_data)} bytes")

            # Receive response
            response = client.recv(4096).decode('utf-8')
            if not response:
                raise ConnectionError("No response from ESPal server")

            # Parse response
            result = json.loads(response)
            ESPalClient.logger.debug(f"Received response: {result}")
            return result
        finally:
            # Close connection
            client.close()

    @staticmethod
    def wait_for_command(cmd_id, timeout=CMD_TIMEOUT):
        """Wait for a command to complete"""
        ESPalClient.logger.info(f"Waiting for command {cmd_id} to complete (timeout: {timeout}s)")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                status = ESPalClient.send_command({'type': 'status'})
                if status.get('success', False):
                    if not status.get('status', {}).get('is_building', False):
                        ESPalClient.logger.info(f"Command {cmd_id} completed")
                        return True
            except:
                pass
            time.sleep(1)

        ESPalClient.logger.warning(f"Command {cmd_id} timed out after {timeout}s")
        return False

    @staticmethod
    def quit_server():
        """Tell the server to quit"""
        try:
            return ESPalClient.send_command({'type': 'quit'})
        except:
            return {'success': False, 'error': 'Failed to communicate with server'}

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
        self.logger = logging.getLogger('ESPal')
        self.logger.info("Initializing ESPal...")
        
        self.project_dir = project_dir or os.getcwd()
        self.specific_device = device

        # Detect build system
        self.build_system, self.config = detect_build_system(self.project_dir)
        self.logger.info(f"Detected build system: {self.build_system}")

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

        # Initialize server
        self.server = ESPalServer(self)

        # Signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        # Initialize firmware manager
        self.firmware_manager = FirmwareManager()

    def _signal_handler(self, sig, frame):
        """
        Handle signals (e.g., Ctrl+C)
        """
        if sig in (signal.SIGINT, signal.SIGTERM):
            self.logger.info(f"Received signal {sig}, exiting...")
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
        self.logger.info(f"Device state changed: {device} {'connected' if connected else 'disconnected'}")
        
        if connected:
            print(f"Device connected: {device}")

            # Check if this is a new device path for the same physical device
            if self.current_device != device:
                old_device = self.current_device
                self.current_device = device

                # If we were monitoring the old device, switch to the new one
                if self.is_monitoring and old_device:
                    self.logger.info(f"Device path changed from {old_device} to {device}")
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
                self.logger.info("Restarting monitor after reset")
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
                    self.logger.info(f"Device appears to have reconnected as {new_device}")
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
                        self.logger.info("Stopping monitor due to device disconnect")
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
        self.logger.info(f"Build completed with exit code: {exit_code}")
        self.is_building = False

        # If build was successful, process artifacts
        if exit_code == 0:
            try:
                build_info = self.firmware_manager.process_build_artifacts(
                    self.project_dir,
                    self.build_system,
                    self.config.get_default_environment() if self.config else None
                )
                self.logger.info(f"Build artifacts processed: {len(build_info.get('artifacts', []))} files")
                
                # Cleanup old builds (keep last 10)
                self.firmware_manager.cleanup_old_builds(keep_count=10)
                
            except Exception as e:
                self.logger.error(f"Error processing build artifacts: {e}")

        # If we stopped monitoring for a build/upload, restart it
        if self.reset_pending and not self.is_monitoring:
            self.logger.info("Restarting monitor after build/upload completion")
            # Wait a moment for device to reconnect if necessary
            time.sleep(1)
            self.reset_pending = False

            # Find device again
            if not self.current_device:
                self.current_device = self.device_detector.find_device()

            if self.current_device:
                self.start_monitor()
            else:
                self.logger.warning("Device not found after build, waiting for reconnection")
                print("Waiting for device to reconnect...")
                self.device_detector.start_monitoring()

    def detect_device(self):
        """
        Detect ESP32 device

        Returns:
            str: Device path if found, None otherwise
        """
        self.logger.debug("Detecting device...")
        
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
        self.logger.info(f"Starting monitor (baudrate: {baudrate})")
        
        if self.is_monitoring:
            self.logger.warning("Already monitoring")
            print("Already monitoring.")
            return True

        # Make sure we have a device
        if not self.current_device:
            if not self.detect_device():
                self.logger.error("No device found to monitor")
                print("No device found to monitor.")
                return False

        # Use provided baudrate or get from config
        if baudrate is None:
            baudrate = self.get_baudrate()

        self.logger.info(f"Starting monitor on {self.current_device} at {baudrate} baud")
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
            self.logger.info("Monitor started successfully")
            return True
        else:
            self.logger.error("Failed to start monitor")
            print("Failed to start monitor.")
            self.monitor = None
            return False

    def stop_monitor(self):
        """
        Stop serial monitoring

        Returns:
            bool: True if successfully stopped, False otherwise
        """
        self.logger.info("Stopping monitor...")
        
        if not self.is_monitoring or not self.monitor:
            self.logger.warning("Monitor not running")
            return False

        self.monitor.stop()
        self.monitor = None
        self.is_monitoring = False
        self.logger.info("Monitor stopped")
        return True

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

    def run_build_command(self, command_type, command=None):
        """
        Run a build-related command

        Args:
            command_type: Type of command (build, upload, clean)
            command: Command to run, if None, generate from build system

        Returns:
            bool: True if command started successfully
        """
        self.logger.info(f"run_build_command called: type={command_type}, command={command}")
        
        # Stop monitoring if running (will restart after build)
        was_monitoring = self.is_monitoring
        if was_monitoring:
            self.logger.info("Stopping monitor for build/upload operation")
            print("Pausing monitor for build...")
            self.stop_monitor()
            self.reset_pending = True

        # Check if command is already provided (for platform-specific commands)
        if command and (command.startswith("platformio") or command.startswith("arduino-cli") or command.startswith("idf.py")):
            # Platform-specific command provided, enhance it with full paths if needed
            if command.startswith("platformio"):
                # Find platformio path
                project_pio = os.path.join(self.project_dir, "pio-env/bin/platformio")
                global_pio = "/home/jem/.platformio/penv/bin/platformio"
                
                if os.path.exists(project_pio):
                    pio_path = project_pio
                elif os.path.exists(global_pio):
                    pio_path = global_pio
                else:
                    import shutil
                    pio_path = shutil.which("platformio")
                    if not pio_path:
                        self.logger.error("PlatformIO not found!")
                        print("Error: PlatformIO not found!")
                        return False
                
                # Replace platformio with full path
                command = command.replace("platformio", pio_path, 1)
                
            elif command.startswith("arduino-cli") and command_type == "upload":
                # Add port for arduino upload if not present
                if "--port" not in command and self.current_device:
                    command = command.replace(" .", f" --port {self.current_device} .")
                    
            elif command.startswith("idf.py") and "flash" in command:
                # Add port for ESP-IDF flash if not present
                if "-p" not in command and self.current_device:
                    command = command.replace(" flash", f" -p {self.current_device} flash")
        
        elif not command and self.build_system:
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
                        self.logger.error("PlatformIO not found!")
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
                        port_arg = f"--port {port}" if port else ""
                        command = f"arduino-cli upload --fqbn {board} {port_arg} ."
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
            self.logger.error(f"No {command_type} command specified or build system detected")
            print(f"No {command_type} command specified or build system detected")
            return False

        # Define output callback to display in console
        def output_callback(data, is_stderr=False):
            if is_stderr:
                sys.stderr.write(data)
            else:
                sys.stdout.write(data)
            sys.stdout.flush()

        # Run the command
        self.logger.info(f"Executing {command_type} command: {command}")
        print(f"Running {command_type} command: {command}")

        if command_type == "build":
            result = self.builder.build(command, output_callback, cwd=self.project_dir)
        elif command_type == "upload":
            result = self.builder.upload(command, output_callback, cwd=self.project_dir)
        elif command_type == "clean":
            result = self.builder.clean(command, output_callback, cwd=self.project_dir)
        else:
            self.logger.error(f"Unknown command type: {command_type}")
            print(f"Unknown command type: {command_type}")
            return False

        if result:
            self.is_building = True
            self.logger.info(f"{command_type} command started successfully")
            return True
        else:
            self.logger.error(f"Failed to start {command_type} command")
            print(f"Failed to start {command_type} command")

            # If we stopped monitoring, but failed to start build, restart it
            if was_monitoring and self.reset_pending:
                self.logger.info("Restarting monitor after failed command start")
                print("Restarting monitor...")
                self.reset_pending = False
                self.start_monitor()

            return False

    def _monitor_exited(self):
        """
        Handle monitor exit
        """
        self.logger.info("Monitor exited")
        self.monitor = None
        self.is_monitoring = False

    def cleanup(self):
        """Clean up resources"""
        self.logger.info("Cleaning up ESPal resources")
        
        # Stop monitoring
        if self.is_monitoring:
            self.stop_monitor()
        
        # Stop building
        if self.is_building:
            self.builder.terminate()
            self.is_building = False
        
        # Stop device detection
        self.device_detector.stop_monitoring()
        
        # Stop server
        if self.server:
            self.server.stop()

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
    
    # Get base directory for logs
    espal_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log_dir = os.path.join(espal_dir, "logs")
    build_log_dir = os.path.join(log_dir, "build")
    monitor_log_dir = os.path.join(log_dir, "monitor")
    
    # Use RawDescriptionHelpFormatter to preserve formatting in the epilog
    parser = argparse.ArgumentParser(
        description='ESPal - ESP32 Development Tool (Client-Server Architecture)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  espal list                                      - List available ESP32 devices
  espal monitor                                   - Monitor the first available device
  espal build                                     - Build the current project
  espal upload                                    - Upload firmware to the device
  espal run                                       - Build and upload firmware
  espal clean                                     - Clean build artifacts
  espal status                                    - Check status of ESPal server
  espal quit                                      - Exit ESPal server cleanly

Platform-specific commands:
  espal platformio esp32dev build                 - Build using PlatformIO
  espal platformio esp32dev upload                - Upload using PlatformIO
  espal platformio esp32dev run                   - Build and upload using PlatformIO
  espal platformio esp32dev clean                 - Clean PlatformIO build
  espal platformio esp32dev monitor               - Monitor using PlatformIO

  espal arduino esp32:esp32:esp32 build           - Build using Arduino CLI
  espal arduino esp32:esp32:esp32 upload          - Upload using Arduino CLI
  espal arduino esp32:esp32:esp32 clean           - Clean Arduino build

  espal espidf esp32 build                        - Build using ESP-IDF
  espal espidf esp32 flash                        - Flash using ESP-IDF
  espal espidf esp32 clean                        - Clean ESP-IDF build
''')
    
    # Global options
    parser.add_argument('--device', '-d', help='Serial device path')
    parser.add_argument('--baudrate', '-b', type=int, help='Serial baudrate')
    parser.add_argument('--project', '-p', help='Project directory path')
    parser.add_argument('--force-new', action='store_true', help='Force starting a new ESPal instance')
    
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
    
    # Clean command
    clean_parser = subparsers.add_parser('clean', help='Clean the project')
    clean_parser.add_argument('clean_args', nargs='?', help='Clean command to run')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Build and upload firmware')
    run_parser.add_argument('run_args', nargs='?', help='Run command arguments')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List available devices')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Check ESPal server status')
    
    # Quit command
    quit_parser = subparsers.add_parser('quit', help='Cleanly exit any running ESPal instances')
    
    # Platform-specific commands
    platformio_parser = subparsers.add_parser('platformio', help='PlatformIO commands')
    platformio_parser.add_argument('environment', help='PlatformIO environment')
    platformio_parser.add_argument('platformio_command', help='PlatformIO command (build, upload, run, clean, monitor)')
    
    arduino_parser = subparsers.add_parser('arduino', help='Arduino commands')
    arduino_parser.add_argument('board', help='Arduino board (e.g. esp32:esp32:esp32)')
    arduino_parser.add_argument('arduino_command', help='Arduino command (build, upload, clean, monitor)')
    
    espidf_parser = subparsers.add_parser('espidf', help='ESP-IDF commands')
    espidf_parser.add_argument('target', nargs='?', help='ESP-IDF target chip')
    espidf_parser.add_argument('espidf_command', help='ESP-IDF command (build, flash, monitor, clean)')
    
    args = parser.parse_args()
    
    # Display help if no command provided
    if args.command is None:
        parser.print_help()
        return 0
    
    # Handle list command separately since it doesn't need a server
    if args.command == 'list':
        devices = list_esp_devices()
        if not devices:
            print("No ESP32 devices found.")
        else:
            print(f"Found {len(devices)} ESP32 device(s):")
            for i, device in enumerate(devices):
                print(f"{i+1}. {device['device']} - {device['description']} ({device['vendor']})")
        return 0
    
    # For all other commands, check if we should use an existing server or start a new one
    if not args.force_new and ESPalClient.is_server_running():
        # Use existing server
        logger.info(f"Using existing server for command: {args.command}")
        
        try:
            if args.command == 'monitor':
                # Monitoring requires special handling - we need to start it on the server
                # For now, let's just return that monitoring via client isn't supported
                print("Monitoring via client is not yet supported. Please use the main instance.")
                return 1
            
            elif args.command == 'build':
                # Send build command to server
                response = ESPalClient.send_command({
                    'type': 'build',
                    'args': args.build_args
                })
                
                if response.get('success', False):
                    print(response.get('message', 'Build command sent to server'))
                    # Wait for completion if needed
                    if not ESPalClient.wait_for_command('build'):
                        print("Build command timed out")
                        return 1
                    return 0
                else:
                    print(f"Error: {response.get('error', 'Unknown error')}")
                    return 1
            
            elif args.command == 'upload':
                # Send upload command to server
                response = ESPalClient.send_command({
                    'type': 'upload',
                    'args': args.upload_args
                })
                
                if response.get('success', False):
                    # Display message with timestamp
                    timestamp = response.get('timestamp', datetime.datetime.now().strftime('%Y/%m/%d %H:%M'))
                    print(f"Upload started at {timestamp}")
                    
                    # Wait for completion if needed
                    if not ESPalClient.wait_for_command('upload'):
                        print("Upload command timed out")
                        return 1
                    return 0
                else:
                    print(f"Error: {response.get('error', 'Unknown error')}")
                    return 1
            
            elif args.command == 'status':
                # Get status from server
                response = ESPalClient.send_command({'type': 'status'})
                
                if response.get('success', False):
                    status = response.get('status', {})
                    print(f"ESPal Server Status (PID: {status.get('pid', 'unknown')})")
                    print(f"  Building: {status.get('is_building', False)}")
                    print(f"  Monitoring: {status.get('is_monitoring', False)}")
                    print(f"  Current device: {status.get('current_device', 'None')}")
                    print(f"  Project directory: {status.get('project_dir', 'Unknown')}")
                    print(f"  Build system: {status.get('build_system', 'None')}")
                    return 0
                else:
                    print(f"Error: {response.get('error', 'Unknown error')}")
                    return 1
            
            elif args.command == 'quit':
                # Send quit command to server
                response = ESPalClient.quit_server()
                
                if response.get('success', False):
                    print(response.get('message', 'ESPal server shutting down'))
                    return 0
                else:
                    print(f"Error: {response.get('error', 'Failed to communicate with server')}")
                    return 1
            
            elif args.command == 'run':
                # Send run command to server
                response = ESPalClient.send_command({
                    'type': 'run',
                    'args': args.run_args
                })
                
                if response.get('success', False):
                    # Display message with timestamp
                    timestamp = response.get('timestamp', datetime.datetime.now().strftime('%Y/%m/%d %H:%M'))
                    print(f"Run command started at {timestamp} (build then upload)")
                    
                    # Wait for completion
                    if not ESPalClient.wait_for_command('run', timeout=120):
                        print("Run command timed out")
                        return 1
                    return 0
                else:
                    print(f"Error: {response.get('error', 'Unknown error')}")
                    return 1
            
            elif args.command == 'clean':
                # Send clean command to server  
                response = ESPalClient.send_command({
                    'type': 'clean',
                    'args': args.clean_args
                })
                
                if response.get('success', False):
                    print(response.get('message', 'Clean command sent to server'))
                    # Wait for completion
                    if not ESPalClient.wait_for_command('clean'):
                        print("Clean command timed out")
                        return 1
                    return 0
                else:
                    print(f"Error: {response.get('error', 'Unknown error')}")
                    return 1
            
            elif args.command == 'platformio':
                # Handle PlatformIO commands
                env = args.environment
                cmd = args.platformio_command
                
                if cmd == 'monitor':
                    # Just start the monitor (not supported via client yet)
                    print("Monitor via client is not yet supported. Please use the main instance.")
                    return 1
                else:
                    # Map to standard commands
                    command_map = {
                        'build': 'build',
                        'upload': 'upload',
                        'run': 'run',
                        'clean': 'clean'
                    }
                    
                    if cmd not in command_map:
                        print(f"Unknown PlatformIO command: {cmd}")
                        return 1
                    
                    # For client mode, just pass the simple command 
                    # The server will figure out the correct path
                    pio_command = f"platformio run -e {env}"
                    if cmd == 'upload':
                        pio_command += " --target upload"
                    elif cmd == 'clean':
                        pio_command += " --target clean"
                    
                    # Send to server
                    response = ESPalClient.send_command({
                        'type': command_map[cmd],
                        'args': pio_command
                    })
                    
                    if response.get('success', False):
                        print(response.get('message', f'{cmd} command sent to server'))
                        if not ESPalClient.wait_for_command(command_map[cmd]):
                            print(f"{cmd} command timed out")
                            return 1
                        return 0
                    else:
                        print(f"Error: {response.get('error', 'Unknown error')}")
                        return 1
            
            elif args.command == 'arduino':
                # Handle Arduino commands
                board = args.board
                cmd = args.arduino_command
                
                if cmd == 'monitor':
                    # Just start the monitor (not supported via client yet)
                    print("Monitor via client is not yet supported. Please use the main instance.")
                    return 1
                else:
                    # Map to standard commands
                    command_map = {
                        'build': 'build',
                        'upload': 'upload',
                        'clean': 'clean'
                    }
                    
                    if cmd not in command_map:
                        print(f"Unknown Arduino command: {cmd}")
                        return 1
                    
                    # Build Arduino-specific command
                    if cmd == 'build':
                        arduino_command = f"arduino-cli compile --fqbn {board} ."
                    elif cmd == 'upload':
                        # For client mode, let the server figure out the port
                        arduino_command = f"arduino-cli upload --fqbn {board} ."
                    elif cmd == 'clean':
                        arduino_command = f"arduino-cli compile --clean --fqbn {board} ."
                    
                    # Send to server
                    response = ESPalClient.send_command({
                        'type': command_map[cmd],
                        'args': arduino_command
                    })
                    
                    if response.get('success', False):
                        print(response.get('message', f'{cmd} command sent to server'))
                        if not ESPalClient.wait_for_command(command_map[cmd]):
                            print(f"{cmd} command timed out")
                            return 1
                        return 0
                    else:
                        print(f"Error: {response.get('error', 'Unknown error')}")
                        return 1
            
            elif args.command == 'espidf':
                # Handle ESP-IDF commands
                target = args.target
                cmd = args.espidf_command
                
                if cmd == 'monitor':
                    # Just start the monitor (not supported via client yet)
                    print("Monitor via client is not yet supported. Please use the main instance.")
                    return 1
                else:
                    # Map to standard commands
                    command_map = {
                        'build': 'build',
                        'flash': 'upload',
                        'clean': 'clean'
                    }
                    
                    if cmd not in command_map:
                        print(f"Unknown ESP-IDF command: {cmd}")
                        return 1
                    
                    # Build ESP-IDF-specific command
                    target_arg = f"-B build-{target}" if target else ""
                    
                    if cmd == 'build':
                        idf_command = f"idf.py {target_arg} build"
                    elif cmd == 'flash':
                        # For client mode, let the server figure out the port
                        idf_command = f"idf.py {target_arg} flash"
                    elif cmd == 'clean':
                        idf_command = f"idf.py {target_arg} clean"
                    
                    # Send to server
                    response = ESPalClient.send_command({
                        'type': command_map[cmd],
                        'args': idf_command
                    })
                    
                    if response.get('success', False):
                        print(response.get('message', f'{cmd} command sent to server'))
                        if not ESPalClient.wait_for_command(command_map[cmd]):
                            print(f"{cmd} command timed out")
                            return 1
                        return 0
                    else:
                        print(f"Error: {response.get('error', 'Unknown error')}")
                        return 1
            
            else:
                print(f"Command '{args.command}' not yet supported via client")
                return 1
            
        except ConnectionError as e:
            print(f"Error: Failed to communicate with ESPal server: {e}")
            print("The server may have crashed. Try running with --force-new")
            return 1
        except Exception as e:
            print(f"Error: {e}")
            return 1
    
    else:
        # Start a new server instance
        logger.info(f"Starting new server instance for command: {args.command}")
        
        espal = ESPal(project_dir=args.project, device=args.device)
        
        # Start the server
        if not espal.server.start():
            print("Failed to start ESPal server")
            return 1
        
        try:
            # Execute requested command directly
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
                timestamp = datetime.datetime.now().strftime('%Y/%m/%d %H:%M')
                print(f"Upload started at {timestamp}")
                
                if not espal.run_build_command('upload', args.upload_args):
                    return 1
                
                # Wait for upload to complete
                while espal.is_building:
                    time.sleep(0.1)
                
                return 0 if espal.builder.get_exit_code() == 0 else 1
            
            elif args.command == 'clean':
                # Clean project
                if not espal.run_build_command('clean', args.clean_args):
                    return 1
                
                # Wait for clean to complete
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
            
            elif args.command == 'status':
                # Get status information
                status = {
                    'is_building': espal.is_building,
                    'is_monitoring': espal.is_monitoring,
                    'current_device': espal.current_device or '',
                    'project_dir': espal.project_dir,
                    'build_system': espal.build_system or '',
                    'pid': os.getpid()
                }
                
                print(f"ESPal Server Status (PID: {status.get('pid', 'unknown')})")
                print(f"  Building: {status.get('is_building', False)}")
                print(f"  Monitoring: {status.get('is_monitoring', False)}")
                print(f"  Current device: {status.get('current_device', 'None')}")
                print(f"  Project directory: {status.get('project_dir', 'Unknown')}")
                print(f"  Build system: {status.get('build_system', 'None')}")
                return 0
            
            elif args.command == 'quit':
                # Quit the server
                espal.server.stop()
                return 0
            
            elif args.command == 'platformio':
                # PlatformIO commands
                env = args.environment
                cmd = args.platformio_command
                
                if cmd == 'monitor':
                    # Just start the monitor
                    if not espal.start_monitor(args.baudrate):
                        return 1
                    espal.wait_for_completion()
                    return 0
                else:
                    # Build PlatformIO-specific command
                    project_pio = os.path.join(espal.project_dir, "pio-env/bin/platformio")
                    global_pio = "/home/jem/.platformio/penv/bin/platformio"
                    
                    if os.path.exists(project_pio):
                        pio_path = project_pio
                    elif os.path.exists(global_pio):
                        pio_path = global_pio
                    else:
                        import shutil
                        pio_path = shutil.which("platformio")
                        if not pio_path:
                            print("Error: PlatformIO not found!")
                            return 1
                    
                    command = f"{pio_path} run -e {env}"
                    if cmd == 'upload':
                        command += " --target upload"
                    elif cmd == 'clean':
                        command += " --target clean"
                    
                    # Execute the command
                    if not espal.run_build_command(cmd, command):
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
                    espal.wait_for_completion()
                    return 0
                else:
                    # Build Arduino-specific command
                    if cmd == 'build':
                        command = f"arduino-cli compile --fqbn {board} ."
                    elif cmd == 'upload':
                        port = args.device or espal.current_device or ""
                        port_arg = f"--port {port}" if port else ""
                        command = f"arduino-cli upload --fqbn {board} {port_arg} ."
                    elif cmd == 'clean':
                        command = f"arduino-cli compile --clean --fqbn {board} ."
                    
                    # Execute the command
                    if not espal.run_build_command(cmd, command):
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
                    espal.wait_for_completion()
                    return 0
                else:
                    # Build ESP-IDF-specific command
                    target_arg = f"-B build-{target}" if target else ""
                    
                    if cmd == 'build':
                        command = f"idf.py {target_arg} build"
                    elif cmd == 'flash':
                        port = args.device or espal.current_device or ""
                        port_arg = f"-p {port}" if port else ""
                        command = f"idf.py {target_arg} {port_arg} flash"
                    elif cmd == 'clean':
                        command = f"idf.py {target_arg} clean"
                    
                    # Execute the command
                    command_type = 'upload' if cmd == 'flash' else cmd
                    if not espal.run_build_command(command_type, command):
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
