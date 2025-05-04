# ESPal - ESP32 Development Collaboration Tool

ESPal is a tool to help ESP32 developers collaborate more efficiently. It provides:

- Automatic device detection
- Serial monitoring with logging
- Build system integration
- Seamless upload handling
- Auto-reconnect on device reset

## Features

- **Device Detection:** Automatically finds ESP32 devices connected to your computer
- **Serial Monitoring:** Watches device output with interactive command console
- **Build Integration:** Supports PlatformIO, Arduino CLI, and ESP-IDF
- **Logging:** Keeps version history of build and monitor logs
- **Collaboration:** Designed for team development with shared device access

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/espal.git
cd espal

# Install the package
pip install -e .
```

## Usage

### Basic Commands

```bash
# List available ESP32 devices
espal list

# Monitor device (auto-detects port and baudrate)
espal monitor

# Build project (detects build system)
espal build

# Upload firmware
espal upload

# Build and upload in one step
espal run

# Clean project
espal clean
```

### Build System Integration

```bash
# PlatformIO commands
espal platformio esp32dev build
espal platformio esp32dev upload
espal platformio esp32dev monitor

# Arduino commands
espal arduino esp32:esp32:esp32doit-devkit-v1 build
espal arduino esp32:esp32:esp32doit-devkit-v1 upload

# ESP-IDF commands
espal espidf build
espal espidf flash
espal espidf monitor
```

### Options

```bash
# Specify device manually
espal -d /dev/ttyUSB0 monitor

# Set baudrate
espal -b 115200 monitor

# Specify project directory
espal -p /path/to/project monitor
```

### Interactive Mode

When in monitor mode, you can use these commands:

- `help` - Show available commands
- `build` - Build the project
- `upload` - Upload firmware
- `clean` - Clean the project
- `reset` - Reset the device
- `baudrate [RATE]` - Get or set baudrate
- `quit` - Exit the monitor

Keyboard shortcuts:
- `Ctrl+B` - Build the project
- `Ctrl+C` - Exit the monitor

## Log Files

ESPal automatically logs build and monitor output with timestamps:

```
logs/
  build/
    build_20250424_121513.log  # Timestamped build logs
    build.log -> build_20250424_121513.log  # Symlink to latest
  monitor/
    monitor_20250424_121520.log  # Timestamped monitor logs
    monitor.log -> monitor_20250424_121520.log  # Symlink to latest
```

## Configuration

ESPal auto-detects settings from:

- **PlatformIO:** Reads platformio.ini for environments, baudrates, and ports
- **Arduino CLI:** Parses sketch.json or looks for comments in .ino files
- **ESP-IDF:** Extracts settings from sdkconfig or CMakeLists.txt

## License

This project is licensed under the MIT License - see the LICENSE file for details.
