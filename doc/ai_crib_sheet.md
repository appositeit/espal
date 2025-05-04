# ESPal AI Crib Sheet

## Quick Reference Guide for AI Usage

### Tool Location
- **Main command**: `espal` (in PATH at `/home/jem/bin/espal`)
- **Project directory**: `/home/jem/development/espal`
- **Test project**: `/home/jem/development/esp32_lcd_1.28`

### Basic Command Structure
```bash
espal [options] <command> [args]

Options:
  --device, -d DEVICE     Serial device path
  --baudrate, -b BAUDRATE Serial baudrate  
  --project, -p PROJECT   Project directory path
  --force-new            Force starting a new ESPal instance
```

### Core Commands

#### 1. List Devices
```bash
espal list
```

#### 2. Monitor Serial Output
```bash
espal monitor                    # Monitor with auto-detected device
espal -d /dev/ttyUSB0 monitor   # Monitor specific device
espal --force-new monitor       # Start new server instance
```

#### 3. Build Project
```bash
espal build
```

#### 4. Upload Firmware
```bash
espal upload
```

#### 5. Build and Upload (Run)
```bash
espal run
```

#### 6. Clean Build Artifacts
```bash
espal clean
```

#### 7. Check Server Status
```bash
espal status
```

#### 8. Quit Server
```bash
espal quit
```

### Platform-Specific Commands

#### PlatformIO
```bash
espal platformio esp32dev build
espal platformio esp32dev upload
espal platformio esp32dev run
espal platformio esp32dev clean
espal platformio esp32dev monitor
```

#### Arduino CLI
```bash
espal arduino esp32:esp32:esp32 build
espal arduino esp32:esp32:esp32 upload
espal arduino esp32:esp32:esp32 clean
espal arduino esp32:esp32:esp32 monitor
```

#### ESP-IDF
```bash
espal espidf esp32 build
espal espidf esp32 flash
espal espidf esp32 clean
espal espidf esp32 monitor
```

### Log Files and Monitoring

#### Main Log File
```bash
# ESPal system log with debug info
tail -f /tmp/espal.log
```

#### Build/Upload/Monitor Logs
```bash
# Latest build log (symlink)
tail -f /home/jem/development/espal/ESPal/logs/build/build.log

# Latest upload log (symlink)  
tail -f /home/jem/development/espal/ESPal/logs/build/upload.log

# Latest clean log (symlink)
tail -f /home/jem/development/espal/ESPal/logs/build/clean.log

# Latest monitor log (symlink) - Serial output from ESP32
tail -f /home/jem/development/espal/ESPal/logs/monitor/monitor.log

# All build logs directory
ls -la /home/jem/development/espal/ESPal/logs/build/

# All monitor logs directory  
ls -la /home/jem/development/espal/ESPal/logs/monitor/
```

### Firmware Management
```bash
# Firmware storage location
ls -la ~/.espal/firmware/builds/

# Latest firmware symlinks
ls -la ~/.espal/firmware/latest/

# Build history metadata
cat ~/.espal/firmware/build_history.json
```

### Recommended AI Workflow

1. **Start a build/upload operation**:
   ```bash
   cd /home/jem/development/esp32_lcd_1.28
   espal run
   ```

2. **Monitor progress in real-time**:
   ```bash
   # In another terminal or command
   tail -f /home/jem/development/espal/ESPal/logs/build/build.log
   ```

3. **Check status if needed**:
   ```bash
   espal status
   ```

4. **View debug information**:
   ```bash
   tail -n 50 /tmp/espal.log
   ```

### Common Troubleshooting

1. **Server already running**:
   ```bash
   espal status    # Check current status
   espal quit      # Stop existing server
   ```

2. **Force new instance**:
   ```bash
   espal --force-new monitor
   ```

3. **Check for device**:
   ```bash
   espal list
   ls -la /dev/ttyUSB* /dev/ttyACM*
   ```

4. **View recent errors**:
   ```bash
   tail -n 100 /tmp/espal.log | grep ERROR
   ```

### Process Management
```bash
# Check running ESPal processes
ps aux | grep espal

# Kill all ESPal processes (emergency)
pkill -f espal
```

### Important Paths
- **Lock file**: `/tmp/espal.lock`
- **Socket file**: `/tmp/espal_socket`
- **Firmware builds**: `~/.espal/firmware/builds/`
- **Latest firmware**: `~/.espal/firmware/latest/`
- **Build logs**: `/home/jem/development/espal/ESPal/logs/build/`
- **Monitor logs**: `/home/jem/development/espal/ESPal/logs/monitor/`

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
   espal status   # Quick server state check
   ```

4. **Monitor multiple logs simultaneously**:
   ```bash
   # Terminal 1: System log
   tail -f /tmp/espal.log
   
   # Terminal 2: Build log
   tail -f /home/jem/development/espal/ESPal/logs/build/build.log
   ```

5. **Clean up when done**:
   ```bash
   espal quit   # Always quit server when finished
   ```

### Example AI Session
```bash
# 1. Navigate to project
cd /home/jem/development/esp32_lcd_1.28

# 2. Check device availability
espal list

# 3. Start clean build and upload
espal clean
espal run

# 4. Monitor progress
tail -f /home/jem/development/espal/ESPal/logs/build/build.log

# 5. Check status if needed
espal status

# 6. Start monitoring after upload
espal monitor

# 7. Clean up when done
espal quit
```

### Client-Server Architecture Notes
- Server maintains persistent serial connection
- Multiple clients can send commands to server
- Use `--force-new` to bypass existing server
- Server automatically releases port for uploads
- Enhanced logging provides detailed debug information
