# ESPal Command Reference

## Basic Commands

### Starting ESPal

```bash
# Start monitor (auto-detects device)
esppal monitor

# Start monitor with specific device
esppal -d /dev/ttyUSB0 monitor

# Start monitor with USB VID:PID
esppal --vidpid 10c4:ea60 monitor

# Start monitor with separate VID and PID
esppal --vid 10c4 --pid ea60 monitor
```

### Listing Devices

```bash
# List all connected ESP32 devices
esppal list
```

### Discovering Device VID/PID

```bash
# Interactive VID/PID discovery
esppal discover

# This will guide you through:
# 1. Disconnecting your device
# 2. Connecting your device
# 3. Display the VID:PID and configuration examples
```

### Uploading Firmware

```bash
# Upload firmware to ESP32
esppal upload

# Upload to specific device by VID:PID
esppal --vidpid 10c4:ea60 upload
```

### Building Project

```bash
# Build the project
esppal build

# Build and upload in one command
esppal run
```

### Cleaning Project

```bash
# Clean build files
esppal clean
```

### Quitting ESPal

```bash
# Cleanly exit ESPal
esppal quit
```

## Interactive Commands (While Monitor is Running)

When the monitor is running, you can use these commands:

- `build` - Build the project
- `upload` - Upload firmware
- `clean` - Clean the project
- `reset` - Reset the device
- `baudrate [rate]` - Change or view baudrate
- `quit` - Exit ESPal

## Keyboard Shortcuts

- `Ctrl+B` - Build the project

## Troubleshooting

### Server Stuck or Unresponsive

If the server gets stuck:

1. First try the quit command:
   ```bash
   esppal_cs quit
   ```

2. If that doesn't work, kill all ESPal processes:
   ```bash
   pkill -f esppal
   ```

3. Remove any stale socket files:
   ```bash
   rm -f /tmp/esppal_socket
   rm -f /tmp/esppal.lock
   ```

### Upload Hanging

If upload hangs, it's likely because the server is stuck in a "building" state:

1. Check status:
   ```bash
   esppal_cs status
   ```

2. If building is stuck, quit and restart:
   ```bash
   esppal_cs quit
   esppal_cs monitor
   ```

## USB Device Selection

ESPal provides multiple ways to identify and select ESP32 devices:

### Device Detection Priority

ESPal searches for devices in this order:
1. Specific device path (`--device` or `-d`)
2. VID/PID from command line (`--vidpid` or `--vid`/`--pid`)
3. VID/PID from platformio.ini (`upload_vidpid`)
4. Port from platformio.ini (`upload_port`)
5. Auto-detection (first ESP32 device found)

### Using VID/PID in platformio.ini

Add to your `platformio.ini`:

```ini
[env:esp32dev]
platform = espressif32
board = esp32dev
monitor_speed = 115200

# Option 1: Combined format
upload_vidpid = 10c4:ea60

# Option 2: Separate format
upload_vid = 10c4
upload_pid = ea60
```

### Common ESP32 VID:PID Combinations

- `10c4:ea60` - Silicon Labs CP2102 (very common)
- `1a86:7523` - CH340 USB-to-serial chip
- `0403:6001` - FTDI FT232
- `303a:1001` - Espressif USB JTAG/serial debug unit

### Finding Your Device's VID:PID

```bash
# Method 1: Interactive discovery (Recommended)
esppal discover
# Follow the prompts to disconnect/reconnect device
# ESPal will show VID:PID and configuration examples

# Method 2: Use ESPal list
esppal list

# Method 3: Use lsusb (Linux)
lsusb

# Method 4: Use helper script
/home/jem/bin/usb_diff2.sh  # Plug in device when prompted
```

**Example discover session:**

```
$ esppal discover

╔═══════════════════════════════════════════════════════╗
║          ESPal USB Device Discovery                   ║
╚═══════════════════════════════════════════════════════╝

This tool will help you find your ESP32 device's VID:PID.

Step 1: Disconnect your ESP32 device from USB
Press Enter when device is disconnected...

Scanning USB ports...

Step 2: Connect your ESP32 device to USB
Press Enter when device is connected...

Scanning USB ports...

✓ Device discovered!

============================================================
  Device Path:  /dev/ttyUSB0
  Description:  CP2102 USB to UART Bridge Controller
  Vendor:       Silicon Labs
  VID:PID:      10c4:ea60
============================================================

To use this device with ESPal:

1. Add to your platformio.ini:

  [env:your_environment]
  platform = espressif32
  board = your_board
  upload_vidpid = 10c4:ea60

2. Then use ESPal normally:

  esppal monitor
```

### Working with Multiple Devices

Configure multiple environments in `platformio.ini`:

```ini
[env:main_board]
platform = espressif32
board = esp32dev
upload_vidpid = 10c4:ea60  # CP2102

[env:debug_board]
platform = espressif32
board = esp32dev
upload_vidpid = 1a86:7523  # CH340
```

Then work with each independently:

```bash
# Terminal 1: Monitor main board
esppal platformio main_board monitor

# Terminal 2: Monitor debug board
esppal platformio debug_board monitor
```

## Server Architecture

ESPal provides direct serial communication:
- Automatically manages serial port access
- Releases port for uploads when needed
- Reconnects monitor after upload completion
