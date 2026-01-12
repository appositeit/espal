# Espal Project Overview

## Project Purpose

Espal is a client-server tool designed to manage ESP32 development workflow, specifically addressing the common problem of serial port conflicts between monitoring and uploading firmware.

## Core Problems Addressed

1. **Serial Port Conflicts**: Can't monitor and upload simultaneously due to port locking
2. **Manual Workflow**: Developers must manually stop monitoring, upload, then restart monitoring
3. **File Management**: No standardized way to track latest firmware versions
4. **Disconnected Tools**: Monitoring and uploading are separate processes

## Solution Architecture

### Client-Server Model
- **Server**: Maintains persistent serial connection, manages port access
- **Client**: Sends commands to server (monitor, upload, etc.)
- **Communication**: Uses Unix domain socket for IPC

### Key Features
1. **Automated Port Management**
   - Automatically controls serial port access
   - Releases port for uploads automatically
   - Reconnects monitor after upload completion

2. **USB Device Detection**
   - Auto-detects ESP32 devices by USB Vendor/Product ID
   - Supports multiple devices simultaneously
   - Reliable device identification even when port numbers change
   - Configuration via platformio.ini or command line

3. **Integrated Workflow**
   - Single command interface for monitoring and uploading
   - Automatic monitor restart after uploads
   - Status feedback during operations
   - Interactive commands during monitoring

4. **File Management**
   - Tracks firmware build artifacts
   - Creates standardized symlinks to latest versions
   - Manages build history
   - Timestamped logging for builds and monitoring

## Current Status

The current implementation includes:
- ✅ Serial monitoring with logging
- ✅ Build and upload integration
- ✅ USB VID/PID device detection
- ✅ Interactive command interface
- ✅ Multiple device support
- ✅ PlatformIO, Arduino CLI, and ESP-IDF support
- ✅ Automatic monitor pause/resume for uploads
- ✅ Timestamped build and monitor logs

Areas for enhancement:
- Upload progress reporting
- Advanced file management
- Connection recovery improvements

## Development Goals

### Phase 1: Core Upload Integration
- Implement upload command in server
- Add monitor stop/start functionality
- Direct PlatformIO upload execution

### Phase 2: File Management
- Track firmware files
- Create latest version symlinks
- Manage build artifacts

### Phase 3: Robustness
- Add comprehensive error handling
- Implement retry logic
- Add connection recovery

### Phase 4: Enhanced Features
- Upload progress reporting
- Build history tracking
- Configuration management

## Technical Requirements

- Python 3.x
- PlatformIO CLI
- Unix domain socket support
- ESP32 device connected via USB

## Project Structure

```
/home/jem/development/esppal/
├── doc/
│   ├── project_overview.md
│   ├── progress/
│   └── api.md
├── src/
│   ├── client/
│   ├── server/
│   └── common/
├── tests/
└── examples/
```

## Development Principles

1. **Modularity**: Build reusable components
2. **Testability**: Write unit tests for all modules
3. **Incremental Development**: Implement features in phases
4. **Error Resilience**: Handle failures gracefully
5. **Clear Documentation**: Maintain up-to-date docs

## Success Criteria

1. Seamless monitor-upload-monitor workflow
2. Zero manual port management
3. Reliable file tracking
4. Robust error recovery
5. Clear status feedback
