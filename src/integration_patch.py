#!/usr/bin/env python3
"""
Integration patch for missing functionality in ESPal client-server
This shows how to integrate the new features into espal_fixed_with_logging.py
"""

# Here's the integration plan:

# 1. Add imports at the top of the file:

import glob
import shutil
import hashlib
import queue
from datetime import datetime

# 2. Add the FirmwareManager class before the ESPalServer class

# 3. Add the missing command handlers to _handle_command method in ESPalServer:

def _handle_command_integrated(self, command):
    """Integrated handle_command with missing functionality"""
    cmd_type = command.get('type')
    self.logger.info(f"Handling command type: {cmd_type}")

    if cmd_type == 'ping':
        # ... existing ping code ...
        return {'success': True, 'message': 'ESPal server is running'}

    elif cmd_type == 'build':
        # ... existing build code ...
        return {'success': True, 'message': 'Build started', 'cmd_id': 'build'}

    elif cmd_type == 'upload':
        # ... existing upload code ...
        return {'success': True, 'message': 'Upload started', 'cmd_id': 'upload'}

    elif cmd_type == 'status':
        # ... existing status code ...
        return {'success': True, 'status': status}

    elif cmd_type == 'quit':
        # ... existing quit code ...
        return {'success': True, 'message': 'ESPal server shutting down'}

    # NEW COMMANDS:
    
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
        
        import threading
        upload_thread = threading.Thread(target=check_and_upload)
        upload_thread.daemon = True
        upload_thread.start()
        
        return {'success': True, 'message': 'Run command started (build then upload)', 'cmd_id': 'run'}
    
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

# 4. Add to main() function to parse new commands:

# In the subparsers section, add:

# Run command
run_parser = subparsers.add_parser('run', help='Build and upload firmware')
run_parser.add_argument('run_args', nargs='?', help='Run command arguments')

# Platform-specific commands
platformio_parser = subparsers.add_parser('platformio', help='PlatformIO commands')
platformio_parser.add_argument('environment', help='PlatformIO environment')
platformio_parser.add_argument('platformio_command', help='PlatformIO command (build, upload, run, clean, monitor)')

arduino_parser = subparsers.add_parser('arduino', help='Arduino commands')
arduino_parser.add_argument('board', help='Arduino board')
arduino_parser.add_argument('arduino_command', help='Arduino command (build, upload, clean, monitor)')

espidf_parser = subparsers.add_parser('espidf', help='ESP-IDF commands')
espidf_parser.add_argument('target', nargs='?', help='ESP-IDF target chip')
espidf_parser.add_argument('espidf_command', help='ESP-IDF command (build, flash, monitor, clean)')

# 5. In the command handling section of main(), add:

elif args.command == 'run':
    # Handle run command through client
    response = ESPalClient.send_command({
        'type': 'run',
        'args': args.run_args
    })
    
    if response.get('success', False):
        print(response.get('message', 'Run command sent to server'))
        # Wait for completion
        if not ESPalClient.wait_for_command('run', timeout=120):
            print("Run command timed out")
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
        # Just start the monitor
        if not espal.start_monitor(args.baudrate):
            return 1
        espal.wait_for_completion()
        return 0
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
        
        # Build PlatformIO-specific command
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

# Similar code for arduino and espidf commands...

# 6. Update the help text in the epilog:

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
  
  espal platformio esp32dev build                 - Build using PlatformIO
  espal platformio esp32dev upload                - Upload using PlatformIO
  espal arduino esp32:esp32:esp32 build           - Build using Arduino CLI
  espal espidf esp32 build                        - Build using ESP-IDF
'''

# 7. Initialize FirmwareManager in ESPal __init__:

def __init__(self, project_dir=None, device=None):
    # ... existing initialization code ...
    
    # Initialize firmware manager
    self.firmware_manager = FirmwareManager()
    
    # ... rest of initialization ...

# 8. Update build completion handler:

def _build_completed(self, exit_code):
    """Handle build completion"""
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
            self.logger.info(f"Build artifacts processed: {len(build_info['artifacts'])} files")
            
            # Cleanup old builds (keep last 10)
            self.firmware_manager.cleanup_old_builds(keep_count=10)
            
        except Exception as e:
            self.logger.error(f"Error processing build artifacts: {e}")

    # ... rest of existing completion code ...
