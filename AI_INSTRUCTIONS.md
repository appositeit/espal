# ESPal AI Instructions

## Overview
ESPal is a client-server tool for ESP32 development that manages serial port conflicts and provides an integrated workflow. This document provides essential information for AI systems to effectively use ESPal.

## Quick Start
```bash
# Basic workflow
cd /home/jem/development/esp32_lcd_1.28
espal list                    # Check connected devices
espal run                     # Build and upload
espal monitor                 # Start serial monitor
espal quit                    # Clean shutdown
```

## Key Commands Reference

### Core Commands
- `espal list` - List ESP32 devices
- `espal monitor` - Serial monitor
- `espal build` - Build project
- `espal upload` - Upload firmware
- `espal run` - Build + Upload
- `espal clean` - Clean artifacts
- `espal status` - Server status
- `espal quit` - Stop server

### Platform Commands
- `espal platformio <env> <command>` - PlatformIO operations
- `espal arduino <board> <command>` - Arduino CLI operations
- `espal espidf <target> <command>` - ESP-IDF operations

## Critical Paths for AI

### Log Files (Always use tail!)
```bash
# System debug log
tail -f /tmp/espal.log

# Build/Upload/Clean logs (symlinks to latest)
tail -f /home/jem/development/espal/ESPal/logs/build/build.log
tail -f /home/jem/development/espal/ESPal/logs/build/upload.log
tail -f /home/jem/development/espal/ESPal/logs/build/clean.log

# Monitor log (serial output from ESP32)
tail -f /home/jem/development/espal/ESPal/logs/monitor/monitor.log
```

### Important Locations
- **Tool**: `/home/jem/bin/espal`
- **Project**: `/home/jem/development/espal`
- **Test Project**: `/home/jem/development/esp32_lcd_1.28`
- **Firmware Storage**: `~/.espal/firmware/`
- **Build Logs**: `/home/jem/development/espal/ESPal/logs/build/`
- **Monitor Logs**: `/home/jem/development/espal/ESPal/logs/monitor/`

## AI Best Practices

1. **Always use `tail -f` for real-time logs**
   - Never read entire log files repeatedly
   - Use `tail -n <lines>` for recent entries

2. **Check project directory first**
   ```bash
   cd /home/jem/development/esp32_lcd_1.28
   ```

3. **Monitor operation progress**
   ```bash
   # Start operation
   espal build
   
   # In another terminal/command:
   tail -f /home/jem/development/espal/ESPal/logs/build/build.log
   ```

4. **Handle server issues**
   ```bash
   espal status              # Check current state
   espal quit                # Stop gracefully
   espal --force-new monitor # Force new instance
   ```

5. **Clean up when done**
   ```bash
   espal quit
   ```

## Common AI Workflows

### Build and Upload
```bash
cd /home/jem/development/esp32_lcd_1.28
espal clean
espal run
tail -f /home/jem/development/espal/ESPal/logs/build/build.log
```

### Debug Issues
```bash
espal status
tail -n 50 /tmp/espal.log | grep ERROR
espal quit
espal --force-new monitor
```

### Platform-Specific Build
```bash
cd /home/jem/development/esp32_lcd_1.28
espal platformio esp32dev build
tail -f /home/jem/development/espal/ESPal/logs/build/build.log
```

## Additional Documentation

For detailed information, refer to:
- `/home/jem/development/espal/doc/ai_crib_sheet.md` - Comprehensive reference
- `/home/jem/development/espal/doc/ai_quick_reference.md` - Quick command reference
- `/home/jem/development/espal/doc/ai_example_session.md` - Example workflows
- `/home/jem/development/espal/doc/ai_troubleshooting.md` - Troubleshooting guide

## Critical Notes for AI

1. **Never use `cat` on log files** - Always use `tail`
2. **Server is persistent** - One server handles multiple operations
3. **Use `--force-new` carefully** - Only when server is unresponsive
4. **Monitor specific logs** - Each operation has its own log file
5. **Clean up resources** - Always run `espal quit` when done
