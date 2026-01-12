# ESPal AI Quick Reference

## Essential Commands
```bash
esppal list                  # List ESP32 devices
esppal discover              # Discover device VID/PID (interactive)
esppal monitor              # Start serial monitor
esppal build                # Build project
esppal upload               # Upload firmware
esppal run                  # Build + Upload
esppal clean                # Clean build files
esppal quit                 # Exit ESPal
```

## Device Selection Options
```bash
# Auto-detect (default)
esppal monitor

# Specific device path
esppal -d /dev/ttyUSB0 monitor

# By USB VID:PID
esppal --vidpid 10c4:ea60 monitor
esppal --vid 10c4 --pid ea60 monitor
```

## Platform Commands
```bash
# PlatformIO
esppal platformio esp32dev build
esppal platformio esp32dev upload

# Arduino
esppal arduino esp32:esp32:esp32 build

# ESP-IDF
esppal espidf esp32 flash
```

## Key Log Files (Use tail!)
```bash
# System log
tail -f /tmp/esppal.log

# Build progress
tail -f /home/jem/development/esppal/ESPal/logs/build/build.log

# Upload progress
tail -f /home/jem/development/esppal/ESPal/logs/build/upload.log

# Monitor output (serial data)
tail -f /home/jem/development/esppal/ESPal/logs/monitor/monitor.log
```

## Important Paths
- **Tool**: `/home/jem/bin/esppal`
- **Project**: `/home/jem/development/esppal`
- **Test Project**: `/home/jem/development/esp32_lcd_1.28`
- **Build Logs**: `/home/jem/development/esppal/ESPal/logs/build/`
- **Firmware**: `~/.esppal/firmware/latest/`

## AI Best Practices
1. Always `cd` to project directory first
2. Use `tail -f` for real-time log monitoring
3. Check `esppal status` frequently
4. Clean up with `esppal quit` when done
5. Use `--force-new` if server issues occur

## Common Workflow
```bash
cd /home/jem/development/esp32_lcd_1.28
esppal clean
esppal run
# In another terminal:
tail -f /home/jem/development/esppal/ESPal/logs/build/build.log
```

## Troubleshooting
```bash
esppal status              # Check if server running
esppal quit                # Stop existing server
esppal --force-new monitor # Start fresh instance
tail -n 50 /tmp/esppal.log | grep ERROR  # Check errors
```
