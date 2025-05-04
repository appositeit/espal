# ESPal Command Reference

## Basic Commands

### Starting ESPal

```bash
# Start monitor (this starts the server if not already running)
espal_cs monitor
```

### Checking Status

```bash
# Check server status
espal_cs status
```

### Uploading Firmware

```bash
# Upload firmware to ESP32
espal_cs upload
```

### Building Project 

```bash
# Build the project
espal_cs build
```

### Quitting ESPal

```bash
# Cleanly shut down the server
espal_cs quit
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
   espal_cs quit
   ```

2. If that doesn't work, kill all ESPal processes:
   ```bash
   pkill -f espal
   ```

3. Remove any stale socket files:
   ```bash
   rm -f /tmp/espal_socket
   rm -f /tmp/espal.lock
   ```

### Upload Hanging

If upload hangs, it's likely because the server is stuck in a "building" state:

1. Check status:
   ```bash
   espal_cs status
   ```

2. If building is stuck, quit and restart:
   ```bash
   espal_cs quit
   espal_cs monitor
   ```

## Server Architecture

ESPal uses a client-server architecture:
- The server maintains the serial connection
- Clients send commands to the server
- Only one server instance runs at a time
- The server automatically releases the serial port for uploads
