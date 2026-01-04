# ESPal AI Quick Reference

## Essential Commands
```bash
espal list                  # List ESP32 devices
espal discover              # Discover device VID/PID (interactive)
espal monitor              # Start serial monitor
espal build                # Build project
espal upload               # Upload firmware
espal run                  # Build + Upload
espal clean                # Clean build files
espal quit                 # Exit ESPal
```

## Device Selection Options
```bash
# Auto-detect (default)
espal monitor

# Specific device path
espal -d /dev/ttyUSB0 monitor

# By USB VID:PID
espal --vidpid 10c4:ea60 monitor
espal --vid 10c4 --pid ea60 monitor
```

## Platform Commands
```bash
# PlatformIO
espal platformio esp32dev build
espal platformio esp32dev upload

# Arduino
espal arduino esp32:esp32:esp32 build

# ESP-IDF
espal espidf esp32 flash
```

## Key Log Files (Use tail!)
```bash
# System log
tail -f /tmp/espal.log

# Build progress
tail -f /home/jem/development/espal/ESPal/logs/build/build.log

# Upload progress
tail -f /home/jem/development/espal/ESPal/logs/build/upload.log

# Monitor output (serial data)
tail -f /home/jem/development/espal/ESPal/logs/monitor/monitor.log
```

## Important Paths
- **Tool**: `/home/jem/bin/espal`
- **Project**: `/home/jem/development/espal`
- **Test Project**: `/home/jem/development/esp32_lcd_1.28`
- **Build Logs**: `/home/jem/development/espal/ESPal/logs/build/`
- **Firmware**: `~/.espal/firmware/latest/`

## AI Best Practices
1. Always `cd` to project directory first
2. Use `tail -f` for real-time log monitoring
3. Check `espal status` frequently
4. Clean up with `espal quit` when done
5. Use `--force-new` if server issues occur

## Common Workflow
```bash
cd /home/jem/development/esp32_lcd_1.28
espal clean
espal run
# In another terminal:
tail -f /home/jem/development/espal/ESPal/logs/build/build.log
```

## Troubleshooting
```bash
espal status              # Check if server running
espal quit                # Stop existing server
espal --force-new monitor # Start fresh instance
tail -n 50 /tmp/espal.log | grep ERROR  # Check errors
```
