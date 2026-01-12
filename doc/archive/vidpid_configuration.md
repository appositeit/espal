# USB VID/PID Configuration Guide

## Overview

ESPal can automatically detect ESP32 devices using USB Vendor ID (VID) and Product ID (PID). This feature is especially useful when:
- Working with multiple ESP32 boards simultaneously
- Device paths like `/dev/ttyUSB0` change after reconnection
- Sharing configurations across different machines

## Quick Start

### 1. Discover Your Device's VID/PID

```bash
# Interactive discovery
esppal discover

# Follow the prompts:
# 1. Disconnect your ESP32 device
# 2. Press Enter
# 3. Reconnect your ESP32 device
# 4. ESPal will display the VID:PID
```

### 2. Add to platformio.ini

Copy the VID:PID from the discover command and add to your `platformio.ini`:

```ini
[env:esp32dev]
platform = espressif32
board = esp32dev
monitor_speed = 115200
upload_vidpid = 10c4:ea60  # Replace with your VID:PID
```

### 3. Use ESPal

ESPal will now automatically find your device:

```bash
esppal monitor  # Auto-finds device by VID:PID from config
esppal upload   # Always uploads to the correct device
```

## Configuration Formats

### Combined Format (Recommended)

```ini
[env:esp32dev]
upload_vidpid = 10c4:ea60
```

### Separate Format

```ini
[env:esp32dev]
upload_vid = 10c4
upload_pid = ea60
```

## Common VID:PID Combinations

| VID:PID     | Chip          | Description                                      |
|-------------|---------------|--------------------------------------------------|
| 10c4:ea60   | CP2102/CP2104 | Silicon Labs USB-to-UART (very common on ESP32)  |
| 1a86:7523   | CH340         | Chinese USB-to-serial chip (cheap ESP32 boards)  |
| 0403:6001   | FT232         | FTDI USB-to-serial (quality boards)              |
| 303a:1001   | Native USB    | Espressif USB JTAG/serial (ESP32-S2/S3/C3)      |

## Multiple Device Setup

### Configuration

Configure each environment with its unique VID:PID:

```ini
[env:main_board]
platform = espressif32
board = esp32dev
monitor_speed = 115200
upload_vidpid = 10c4:ea60  # Main board with CP2102

[env:debug_board]
platform = espressif32
board = esp32dev
monitor_speed = 115200
upload_vidpid = 1a86:7523  # Debug board with CH340

[env:test_board]
platform = espressif32
board = esp32-s3-devkitc-1
monitor_speed = 115200
upload_vidpid = 303a:1001  # ESP32-S3 with native USB
```

### Usage

Work with each device independently:

```bash
# Terminal 1: Monitor main board
esppal platformio main_board monitor

# Terminal 2: Upload to debug board
esppal platformio debug_board upload

# Terminal 3: Monitor test board
esppal platformio test_board monitor
```

## Command-Line Override

You can override the configured VID/PID from the command line:

```bash
# Use specific VID:PID
esppal --vidpid 10c4:ea60 monitor

# Separate VID and PID
esppal --vid 10c4 --pid ea60 upload

# Still works with device path
esppal -d /dev/ttyUSB0 monitor
```

## Device Detection Priority

ESPal uses this priority order when detecting devices:

1. **Command-line device path** (`--device` or `-d`)
   ```bash
   esppal -d /dev/ttyUSB0 monitor
   ```

2. **Command-line VID/PID** (`--vidpid` or `--vid`/`--pid`)
   ```bash
   esppal --vidpid 10c4:ea60 monitor
   ```

3. **Config VID/PID** (from `platformio.ini`)
   ```ini
   upload_vidpid = 10c4:ea60
   ```

4. **Config port** (from `platformio.ini`)
   ```ini
   upload_port = /dev/ttyUSB0
   ```

5. **Auto-detection** (first ESP32 device found)

## Finding Your Device's VID/PID

### Method 1: ESPal Discover (Easiest)

```bash
esppal discover
```

This interactive tool guides you through:
1. Disconnecting the device
2. Reconnecting the device
3. Automatically detecting and displaying VID:PID

### Method 2: ESPal List

```bash
esppal list
```

Shows all connected ESP32 devices with their details.

### Method 3: lsusb (Linux)

```bash
lsusb
```

Look for entries like:
```
Bus 001 Device 015: ID 10c4:ea60 Silicon Labs CP210x UART Bridge
```
The VID:PID is `10c4:ea60`.

### Method 4: Helper Script

```bash
/home/jem/bin/usb_diff2.sh
```

Prompts you to plug in the device and shows the VID:PID.

## Troubleshooting

### Device Not Found

```bash
# Check if device is connected
esppal list

# Check USB connection
lsusb

# Try discovery
esppal discover
```

### Wrong Device Selected

If you have multiple devices with the same VID:PID:
- Use different VID:PID combinations if possible
- Or use specific device paths (`--device`)
- Or disconnect other devices temporarily

### VID/PID Not Working

```bash
# Verify the VID/PID is correct
esppal list

# Try command-line override
esppal --vidpid YOUR:VIDPID monitor

# Check platformio.ini syntax
cat platformio.ini | grep vidpid
```

## Best Practices

1. **Use VID/PID for multi-device setups**
   - More reliable than device paths
   - Survives reconnections and reboots

2. **Document your VID/PID in comments**
   ```ini
   [env:main_board]
   upload_vidpid = 10c4:ea60  # CP2102 chip on main development board
   ```

3. **Use `esppal discover` for new devices**
   - Quick and accurate
   - No manual VID/PID lookup needed

4. **Keep a device inventory**
   - Note which board has which VID:PID
   - Helps when boards are disconnected

5. **Test with `esppal list`**
   - Verify detection before uploading
   - Confirms correct device is selected

## Advanced Usage

### Team Collaboration

Share this in your project README:

```markdown
## Device Setup

This project uses VID/PID device detection.

1. Run `esppal discover` to find your device's VID/PID
2. Update `platformio.ini` with your VID:PID
3. Don't commit personal device paths to version control
```

### CI/CD Pipelines

For automated testing with specific hardware:

```bash
# Dockerfile or CI script
esppal --vidpid 10c4:ea60 build
esppal --vidpid 10c4:ea60 upload
```

### Device Aliases

Create shell aliases for common devices:

```bash
# Add to ~/.bashrc
alias esppal-main='esppal --vidpid 10c4:ea60'
alias esppal-debug='esppal --vidpid 1a86:7523'

# Usage
esppal-main monitor
esppal-debug upload
```

## Summary

VID/PID configuration makes ESPal more reliable and flexible:
- ✅ No more guessing which `/dev/ttyUSBx` to use
- ✅ Works reliably with multiple devices
- ✅ Configuration survives device reconnections
- ✅ Easy discovery with `esppal discover`
- ✅ Team-friendly configuration sharing
