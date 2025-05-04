# ESPal AI Troubleshooting Guide

## Common Issues and Solutions

### 1. Server Already Running
**Symptom**: Commands fail with "server already running" or similar
```bash
# Check status
espal status

# If server is stuck, force quit
espal quit

# If quit doesn't work, kill processes
pkill -f espal

# Start fresh
espal --force-new monitor
```

### 2. Device Not Found
**Symptom**: Upload fails, no device detected
```bash
# List available devices
espal list

# Check device permissions
ls -la /dev/ttyUSB* /dev/ttyACM*

# Try specific device
espal -d /dev/ttyACM0 monitor
```

### 3. Build Failures
**Symptom**: Build command fails
```bash
# Check recent build errors
tail -n 100 /home/jem/development/espal/ESPal/logs/build/build.log | grep -i error

# Check system log for details
tail -n 50 /tmp/espal.log | grep ERROR

# Try clean build
espal clean
espal build
```

### 4. Monitor Not Working
**Symptom**: Monitor command fails or shows no output
```bash
# Check if monitor is already running
espal status

# Force new monitor instance
espal --force-new monitor

# Check device connection
espal list
```

### 5. Client-Server Communication Issues
**Symptom**: Commands timeout or fail to connect
```bash
# Check socket file
ls -la /tmp/espal_socket

# Check lock file
ls -la /tmp/espal.lock

# Clean up and restart
rm -f /tmp/espal_socket /tmp/espal.lock
espal --force-new monitor
```

## Debug Information Commands

### Quick Status Check
```bash
espal status
ps aux | grep espal
```

### Recent Errors
```bash
# System errors
tail -n 100 /tmp/espal.log | grep -i error

# Build errors
tail -n 100 /home/jem/development/espal/ESPal/logs/build/build.log | grep -i error
```

### Full Debug Info
```bash
# Show all recent logs
tail -n 50 /tmp/espal.log

# Show process info
ps aux | grep espal

# Show socket status
ls -la /tmp/espal*

# Show device status
espal list
```

## Recovery Procedures

### Complete Reset
```bash
# 1. Kill all processes
pkill -f espal

# 2. Remove socket and lock files
rm -f /tmp/espal_socket /tmp/espal.lock

# 3. Start fresh
cd /home/jem/development/esp32_lcd_1.28
espal --force-new monitor
```

### Build System Reset
```bash
# Clean all build artifacts
espal clean

# Remove PlatformIO cache (if needed)
rm -rf .pio

# Rebuild from scratch
espal build
```

## Best Practices for AI

1. **Always check status first**
   ```bash
   espal status
   ```

2. **Use tail for error checking**
   ```bash
   tail -n 50 /tmp/espal.log | grep -i error
   ```

3. **Force new instance when in doubt**
   ```bash
   espal --force-new monitor
   ```

4. **Clean build for persistent issues**
   ```bash
   espal clean
   espal build
   ```

5. **Monitor specific logs for operations**
   ```bash
   # During build
   tail -f /home/jem/development/espal/ESPal/logs/build/build.log
   
   # During upload
   tail -f /home/jem/development/espal/ESPal/logs/build/upload.log
   ```

## Error Patterns to Recognize

### Pattern 1: Port Access Denied
```
Error: Permission denied: '/dev/ttyUSB0'
```
**Solution**: Check device permissions or run with appropriate privileges

### Pattern 2: Build Tool Not Found
```
Error: PlatformIO not found!
```
**Solution**: Ensure build tools are installed and in PATH

### Pattern 3: Server Communication Failed
```
Error: Failed to communicate with ESPal server
```
**Solution**: Restart server with `--force-new` flag

### Pattern 4: Device Disconnected
```
Device disconnected: /dev/ttyACM0
```
**Solution**: Check physical connection and run `espal list`
