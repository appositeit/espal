# ESPal Daemon Architecture Overview

## Problem Statement

ESP32 development requires sharing a single serial port between two competing needs:

1. **Monitoring** - Continuous observation of device output for debugging
2. **Uploading** - Firmware flashing which requires exclusive port access

The current ESPal implementation stops monitoring during uploads, losing any serial output produced during the build/upload cycle. Additionally, only one process can monitor at a time, preventing scenarios where both a human developer and an AI assistant need simultaneous access to device output.

## Solution: Daemon Architecture

ESPal will adopt a client/server architecture where a persistent daemon owns the serial port and broadcasts data to multiple clients.

```
┌─────────────────────────────────────────────────────────────┐
│                      ESPal Daemon                           │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │              Serial Port Manager                       │ │
│  │                                                        │ │
│  │  ┌──────────┐     ┌────────────────────────────────┐  │ │
│  │  │  Device  │────→│         Ring Buffer            │  │ │
│  │  │  Reader  │     │    (50MB, timestamped)         │  │ │
│  │  └──────────┘     │                                │  │ │
│  │                   │  Markers:                      │  │ │
│  │                   │   - upload_start: idx 1200     │  │ │
│  │                   │   - upload_complete: idx 1450  │  │ │
│  │                   │   - current: idx 2340          │  │ │
│  │                   └────────────────────────────────┘  │ │
│  │                              │                        │ │
│  │                              ▼                        │ │
│  │                   ┌────────────────────────────────┐  │ │
│  │                   │    Client Broadcaster          │  │ │
│  │                   │                                │  │ │
│  │                   │  Client A (user): live         │  │ │
│  │                   │  Client B (AI): since upload   │  │ │
│  │                   │  Client C (log): all           │  │ │
│  │                   └────────────────────────────────┘  │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │              Build Manager                             │ │
│  │                                                        │ │
│  │  - Requests port release from Serial Manager          │ │
│  │  - Executes build/upload commands                     │ │
│  │  - Streams stdout/stderr to ring buffer               │ │
│  │  - Inserts markers at upload boundaries               │ │
│  │  - Returns port to Serial Manager                     │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │              IPC Server                                │ │
│  │                                                        │ │
│  │  Unix socket: /tmp/esppal-{vid}:{pid}.sock             │ │
│  │  Or: /tmp/esppal-{device_hash}.sock                    │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
         │                    │                    │
         ▼                    ▼                    ▼
    ┌─────────┐          ┌─────────┐          ┌─────────┐
    │ Client  │          │ Client  │          │ Client  │
    │ (user)  │          │  (AI)   │          │ (logs)  │
    │ --live  │          │ --since │          │ --tail  │
    │         │          │  upload │          │   100   │
    └─────────┘          └─────────┘          └─────────┘
```

## Core Components

### 1. Ring Buffer

A fixed-size circular buffer (default 50MB, configurable) that stores timestamped entries:

```python
@dataclass
class BufferEntry:
    timestamp: float      # Unix timestamp
    source: str           # "serial", "stdout", "stderr", "marker"
    data: bytes           # Raw data (empty for markers)
    marker: str | None    # Marker name if source == "marker"
```

The buffer supports:
- **Markers**: Named positions (e.g., "upload_start", "upload_complete")
- **Replay**: Iterate from any marker or offset
- **Live streaming**: Subscribe to new entries as they arrive

### 2. Serial Port Manager

Owns the serial connection and handles:
- Continuous reading when port is available
- Graceful release for upload operations
- Automatic reconnection after device reset
- Device path tracking (handles /dev/ttyUSB renumbering)

### 3. Build Manager

Orchestrates build/upload operations:
1. Inserts `upload_start` marker
2. Requests port release from Serial Manager
3. Executes build command, streaming output to buffer
4. Executes upload command (if applicable)
5. Waits for device reconnection
6. Returns port to Serial Manager
7. Inserts `upload_complete` marker

Build stdout/stderr are written to the same ring buffer with `source="stdout"` or `source="stderr"`, allowing clients to see build output alongside serial data.

### 4. IPC Server

Unix domain socket server accepting JSON commands:

```python
# Client -> Server
{"cmd": "subscribe", "mode": "live"}
{"cmd": "subscribe", "mode": "since", "marker": "upload_complete"}
{"cmd": "subscribe", "mode": "tail", "lines": 100}
{"cmd": "build", "args": ["--environment", "esp32dev"]}
{"cmd": "upload"}
{"cmd": "status"}
{"cmd": "shutdown"}

# Server -> Client
{"type": "data", "source": "serial", "ts": 1704355200.123, "data": "base64..."}
{"type": "data", "source": "stdout", "ts": 1704355200.456, "data": "base64..."}
{"type": "marker", "name": "upload_complete", "ts": 1704355200.789}
{"type": "status", "port": "/dev/ttyUSB0", "clients": 2, "buffer_bytes": 1048576}
{"type": "error", "message": "Device not found"}
```

### 5. Daemon Lifecycle

- **Auto-spawn**: First client starts daemon if not running
- **Auto-shutdown**: Daemon exits after 30 minutes of no connected clients
- **One per device**: Each VID:PID combination gets its own daemon instance
- **PID file**: `/tmp/esppal-{vid}:{pid}.pid` for process management

## Client Modes

```bash
# Live streaming (default) - real-time from current position
esppal monitor

# Since last upload - replay buffer from upload_complete marker, then live
esppal monitor --since-upload

# Since port release - replay from when port was last released
esppal monitor --since-release

# Tail mode - last N lines then live
esppal monitor --tail 100

# Replay only (no live, for scripts/analysis)
esppal monitor --replay --since-upload

# Status check
esppal status
```

## Serial Port Handoff Sequence

```
Timeline:
────────────────────────────────────────────────────────────────
Daemon reading serial ───────────┐
                                 │
          Client sends: {"cmd": "upload"}
                                 │
                     [marker: upload_start]
                                 │
          Daemon closes serial port
                                 │
          esptool.py runs ───────┼──────────────────┐
                                 │                  │
          stdout/stderr ─────────┼──► ring buffer   │
                                 │                  │
          Upload completes ──────┼──────────────────┘
                                 │
          Device resets, reconnects (possibly new path)
                                 │
          Daemon reopens serial port
                                 │
                     [marker: upload_complete]
                                 │
Daemon reading serial ───────────┘
```

## Configuration

Settings stored in `~/.config/esppal/config.yaml`:

```yaml
daemon:
  idle_timeout_minutes: 30
  buffer_size_mb: 50

defaults:
  baudrate: 115200
```

Per-project settings remain in `platformio.ini` or equivalent.

## File Locations

| Purpose | Path |
|---------|------|
| Daemon socket | `/tmp/esppal-{vid}:{pid}.sock` |
| Daemon PID file | `/tmp/esppal-{vid}:{pid}.pid` |
| User config | `~/.config/esppal/config.yaml` |
| Log files | `{project}/logs/` (unchanged) |

## Benefits

1. **No lost data**: Serial output captured even during builds
2. **Multiple readers**: User and AI can monitor simultaneously
3. **Historical access**: Replay buffer from any marker
4. **Unified stream**: Build output and serial data in one timeline
5. **Automatic management**: Daemon spawns/shuts down as needed
