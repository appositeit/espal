# ESPal Client-Server Missing Functionality

## High Priority (Core Features)

### 1. Run Command
- Implement `run` command to build and upload in sequence
- Add to client-server protocol
- Ensure proper status reporting

### 2. Client-Based Monitoring
- Enable monitoring through client (currently requires --force-new)
- Stream serial output from server to client
- Handle client disconnection gracefully

### 3. File Management System
- Track firmware build artifacts (.bin, .elf files)
- Create symlinks to latest builds
- Organize builds by timestamp
- Implement build artifact cleanup

### 4. Build System Integration
- Add `platformio` command with environment support
- Add `arduino` command for Arduino CLI
- Add `espidf` command for ESP-IDF
- Support direct command pass-through

## Medium Priority (Robustness)

### 5. Enhanced Error Handling
- Add retry logic for failed operations
- Implement connection recovery
- Better error messages and logging
- Handle device disconnection/reconnection

### 6. Upload Progress Reporting
- Real-time upload progress feedback
- Progress bar or percentage display
- Better status updates during long operations

### 7. Configuration Management
- Persistent configuration file
- Default project settings
- User preferences storage
- Build environment configuration

## Low Priority (Enhanced Features)

### 8. Build History
- Database of past builds
- Build success/failure tracking
- Firmware version tracking
- Build time statistics

### 9. Advanced Monitoring
- Log file capture
- Filter options for serial output
- Timestamp options
- Multiple monitor sessions

### 10. Multiple Device Support
- Handle multiple ESP32 devices
- Device selection interface
- Concurrent operations on different devices

## Implementation Recommendations

1. Start with Run command - essential for workflow
2. Fix client-based monitoring - core functionality
3. Implement basic file management - key feature
4. Add build system commands - flexibility
5. Enhance robustness incrementally
