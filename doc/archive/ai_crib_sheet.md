# ESPal AI Crib Sheet

## Quick Reference Guide for AI Usage

### Tool Location
- **Main command**: `esppal` (in PATH at `/home/jem/bin/esppal`)
- **Project directory**: `/home/jem/development/esppal`
- **Test project**: `/home/jem/development/esp32_lcd_1.28`

### Basic Command Structure
```bash
esppal [options] <command> [args]

Options:
  --device, -d DEVICE     Serial device path
  --baudrate, -b BAUDRATE Serial baudrate  
  --project, -p PROJECT   Project directory path
  --force-new            Force starting a new ESPal instance
```

### Core Commands

#### 1. List Devices
```bash
esppal list
```

#### 2. Monitor Serial Output
```bash
esppal monitor                    # Monitor with auto-detected device
esppal -d /dev/ttyUSB0 monitor   # Monitor specific device
esppal --force-new monitor       # Start new server instance
```

#### 3. Build Project
```bash
esppal build
```

#### 4. Upload Firmware
```bash
esppal upload
```

#### 5. Build and Upload (Run)
```bash
esppal run
```

#### 6. Clean Build Artifacts
```bash
esppal clean
```

#### 7. Check Server Status
```bash
esppal status
```

#### 8. Quit Server
```bash
esppal quit
```

### Platform-Specific Commands

#### PlatformIO
```bash
esppal platformio esp32dev build
esppal platformio esp32dev upload
esppal platformio esp32dev run
esppal platformio esp32dev clean
esppal platformio esp32dev monitor
```

#### Arduino CLI
```bash
esppal arduino esp32:esp32:esp32 build
esppal arduino esp32:esp32:esp32 upload
esppal arduino esp32:esp32:esp32 clean
esppal arduino esp32:esp32:esp32 monitor
```

#### ESP-IDF
```bash
esppal espidf esp32 build
esppal espidf esp32 flash
esppal espidf esp32 clean
esppal espidf esp32 monitor
```

### Log Files and Monitoring

#### Main Log File
```bash
# ESPal system log with debug info
tail -f /tmp/esppal.log
```

#### Build/Upload/Monitor Logs
```bash
# Latest build log (symlink)
tail -f /home/jem/development/esppal/ESPal/logs/build/build.log

# Latest upload log (symlink)  
tail -f /home/jem/development/esppal/ESPal/logs/build/upload.log

# Latest clean log (symlink)
tail -f /home/jem/development/esppal/ESPal/logs/build/clean.log

# Latest monitor log (symlink) - Serial output from ESP32
tail -f /home/jem/development/esppal/ESPal/logs/monitor/monitor.log

# All build logs directory
ls -la /home/jem/development/esppal/ESPal/logs/build/

# All monitor logs directory  
ls -la /home/jem/development/esppal/ESPal/logs/monitor/
```

### Firmware Management
```bash
# Firmware storage location
ls -la ~/.esppal/firmware/builds/

# Latest firmware symlinks
ls -la ~/.esppal/firmware/latest/

# Build history metadata
cat ~/.esppal/firmware/build_history.json
```

### Recommended AI Workflow

1. **Start a build/upload operation**:
   ```bash
   cd /home/jem/development/esp32_lcd_1.28
   esppal run
   ```

2. **Monitor progress in real-time**:
   ```bash
   # In another terminal or command
   tail -f /home/jem/development/esppal/ESPal/logs/build/build.log
   ```

3. **Check status if needed**:
   ```bash
   esppal status
   ```

4. **View debug information**:
   ```bash
   tail -n 50 /tmp/esppal.log
   ```

### Common Troubleshooting

1. **Server already running**:
   ```bash
   esppal status    # Check current status
   esppal quit      # Stop existing server
   ```

2. **Force new instance**:
   ```bash
   esppal --force-new monitor
   ```

3. **Check for device**:
   ```bash
   esppal list
   ls -la /dev/ttyUSB* /dev/ttyACM*
   ```

4. **View recent errors**:
   ```bash
   tail -n 100 /tmp/esppal.log | grep ERROR
   ```

### Process Management
```bash
# Check running ESPal processes
ps aux | grep esppal

# Kill all ESPal processes (emergency)
pkill -f esppal
```

### Important Paths
- **Lock file**: `/tmp/esppal.lock`
- **Socket file**: `/tmp/esppal_socket`
- **Firmware builds**: `~/.esppal/firmware/builds/`
- **Latest firmware**: `~/.esppal/firmware/latest/`
- **Build logs**: `/home/jem/development/esppal/ESPal/logs/build/`
- **Monitor logs**: `/home/jem/development/esppal/ESPal/logs/monitor/`

### Tips for AI

1. **Always use tail -f for logs**: Avoids reading entire log files repeatedly
   ```bash
   tail -f /path/to/log   # Follow log in real-time
   tail -n 50 /path/to/log  # Last 50 lines only
   ```

2. **Check project directory first**:
   ```bash
   cd /home/jem/development/esp32_lcd_1.28  # Or relevant project
   ```

3. **Use status command frequently**:
   ```bash
   esppal status   # Quick server state check
   ```

4. **Monitor multiple logs simultaneously**:
   ```bash
   # Terminal 1: System log
   tail -f /tmp/esppal.log
   
   # Terminal 2: Build log
   tail -f /home/jem/development/esppal/ESPal/logs/build/build.log
   ```

5. **Clean up when done**:
   ```bash
   esppal quit   # Always quit server when finished
   ```

### Example AI Session
```bash
# 1. Navigate to project
cd /home/jem/development/esp32_lcd_1.28

# 2. Check device availability
esppal list

# 3. Start clean build and upload
esppal clean
esppal run

# 4. Monitor progress
tail -f /home/jem/development/esppal/ESPal/logs/build/build.log

# 5. Check status if needed
esppal status

# 6. Start monitoring after upload
esppal monitor

# 7. Clean up when done
esppal quit
```

### Client-Server Architecture Notes
- Server maintains persistent serial connection
- Multiple clients can send commands to server
- Use `--force-new` to bypass existing server
- Server automatically releases port for uploads
- Enhanced logging provides detailed debug information
