# ESPal AI Example Session

## Complete Workflow Example

### 1. Initial Setup and Device Check
```bash
# Navigate to test project
cd /home/jem/development/esp32_lcd_1.28

# Check for connected devices
esppal list

# Check current server status
esppal status
```

### 2. Clean Build and Upload
```bash
# Clean previous build artifacts
esppal clean

# Monitor clean progress
tail -n 20 /home/jem/development/esppal/ESPal/logs/build/clean.log

# Build and upload firmware
esppal run

# Monitor build progress in real-time
tail -f /home/jem/development/esppal/ESPal/logs/build/build.log
# Press Ctrl+C when build completes and upload starts

# Monitor upload progress
tail -f /home/jem/development/esppal/ESPal/logs/build/upload.log
# Press Ctrl+C when upload completes
```

### 3. Serial Monitoring
```bash
# Start serial monitor
esppal monitor

# If monitor is already running on another instance:
esppal --force-new monitor

# View monitor output in real-time (in another terminal)
tail -f /home/jem/development/esppal/ESPal/logs/monitor/monitor.log

# View last 100 lines of monitor output
tail -n 100 /home/jem/development/esppal/ESPal/logs/monitor/monitor.log
```

### 4. Platform-Specific Build Example
```bash
# Using PlatformIO for esp32dev environment
esppal platformio esp32dev build

# Monitor the build
tail -f /home/jem/development/esppal/ESPal/logs/build/build.log
```

### 5. Check System Status
```bash
# View current server status
esppal status

# Check recent system logs
tail -n 50 /tmp/esppal.log

# Check for errors
tail -n 100 /tmp/esppal.log | grep ERROR
```

### 6. Cleanup
```bash
# Stop the ESPal server
esppal quit
```

## Common Patterns for AI

### Pattern 1: Quick Build and Upload
```bash
cd /home/jem/development/esp32_lcd_1.28
esppal run
tail -f /home/jem/development/esppal/ESPal/logs/build/build.log
```

### Pattern 2: Debug Build Issues
```bash
esppal clean
esppal build
tail -n 100 /home/jem/development/esppal/ESPal/logs/build/build.log
tail -n 50 /tmp/esppal.log | grep ERROR
```

### Pattern 3: Monitor Device Output
```bash
esppal list
esppal monitor
# or if needed:
esppal --force-new monitor
```

### Pattern 4: Platform-Specific Operations
```bash
# PlatformIO
esppal platformio esp32dev clean
esppal platformio esp32dev build
esppal platformio esp32dev upload

# Arduino
esppal arduino esp32:esp32:esp32 build
esppal arduino esp32:esp32:esp32 upload

# ESP-IDF
esppal espidf esp32 build
esppal espidf esp32 flash
```

## Important Notes for AI

1. **Always use `tail -f` for real-time monitoring**, not `cat` or reading entire files
2. **Use `tail -n <number>` for checking recent entries** without reading whole logs
3. **Check project directory** before running commands
4. **Use `--force-new` flag** when dealing with stuck servers
5. **Monitor specific log files** for each operation type
6. **Clean up with `esppal quit`** when session is complete

## Log File Reference

| Operation | Log File Path |
|-----------|--------------|
| System Debug | `/tmp/esppal.log` |
| Build Output | `/home/jem/development/esppal/ESPal/logs/build/build.log` |
| Upload Output | `/home/jem/development/esppal/ESPal/logs/build/upload.log` |
| Clean Output | `/home/jem/development/esppal/ESPal/logs/build/clean.log` |
| Monitor Output | `/home/jem/development/esppal/ESPal/logs/monitor/monitor.log` |
| All Build Logs | `/home/jem/development/esppal/ESPal/logs/build/` |
| All Monitor Logs | `/home/jem/development/esppal/ESPal/logs/monitor/` |
