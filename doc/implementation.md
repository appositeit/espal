# ESPal Daemon Implementation Plan

This document tracks the implementation of the ESPal daemon architecture. Each phase includes specific deliverables, acceptance criteria, and required tests.

**Target: 80%+ test coverage**

---

## Phase 1: Core Infrastructure

### 1.1 Ring Buffer Implementation

**File:** `esppal/buffer.py`

**Deliverables:**
- [ ] `BufferEntry` dataclass with timestamp, source, data, marker fields
- [ ] `RingBuffer` class with configurable max size (bytes)
- [ ] Append entries with automatic oldest-entry eviction
- [ ] Insert named markers at current position
- [ ] Iterate from start, from marker, or from byte offset
- [ ] Thread-safe operations (multiple writers, multiple readers)
- [ ] Serialisation for potential persistence (optional)

**Acceptance Criteria:**
- Buffer respects size limit, evicting oldest entries
- Markers survive eviction of entries before them (track by entry index)
- Concurrent read/write from multiple threads without corruption
- Memory usage stays within configured limit

**Tests:** `tests/test_buffer.py`
- [ ] `test_append_and_read` - Basic append and iteration
- [ ] `test_size_limit_eviction` - Entries evicted when buffer full
- [ ] `test_marker_insertion` - Markers inserted at correct position
- [ ] `test_iterate_from_marker` - Iteration starts from marker
- [ ] `test_marker_survives_eviction` - Marker valid after earlier entries evicted
- [ ] `test_invalid_marker` - Graceful handling of unknown marker
- [ ] `test_thread_safety_writes` - Concurrent appends don't corrupt
- [ ] `test_thread_safety_reads` - Concurrent reads during writes
- [ ] `test_empty_buffer` - Edge case handling
- [ ] `test_single_entry` - Edge case with one entry

---

### 1.2 IPC Protocol

**File:** `esppal/protocol.py`

**Deliverables:**
- [ ] Message dataclasses for all client->server commands
- [ ] Message dataclasses for all server->client responses
- [ ] JSON serialisation/deserialisation with validation
- [ ] Framing protocol (length-prefixed or newline-delimited JSON)
- [ ] Error message types

**Message Types:**

Client -> Server:
- `SubscribeCommand(mode, marker?, lines?)`
- `BuildCommand(args)`
- `UploadCommand(args?)`
- `StatusCommand()`
- `ShutdownCommand()`

Server -> Client:
- `DataMessage(source, timestamp, data)`
- `MarkerMessage(name, timestamp)`
- `StatusMessage(port, clients, buffer_bytes, uptime)`
- `ErrorMessage(code, message)`
- `BuildOutputMessage(stream, line)`
- `BuildCompleteMessage(exit_code)`

**Acceptance Criteria:**
- All message types serialise to valid JSON
- Deserialisation validates required fields
- Unknown fields ignored (forward compatibility)
- Binary data (serial bytes) encoded as base64

**Tests:** `tests/test_protocol.py`
- [ ] `test_subscribe_serialization` - Round-trip for subscribe
- [ ] `test_data_message_base64` - Binary data encoding
- [ ] `test_marker_message` - Marker serialisation
- [ ] `test_status_message` - All fields present
- [ ] `test_error_message` - Error formatting
- [ ] `test_invalid_json` - Graceful parse failure
- [ ] `test_missing_required_field` - Validation errors
- [ ] `test_unknown_command` - Unknown command handling
- [ ] `test_framing` - Length-prefix or delimiter handling

---

### 1.3 IPC Server

**File:** `esppal/ipc.py`

**Deliverables:**
- [ ] Unix domain socket server
- [ ] Accept multiple concurrent client connections
- [ ] Parse incoming commands, dispatch to handlers
- [ ] Broadcast data messages to subscribed clients
- [ ] Client session tracking (subscription mode, read position)
- [ ] Graceful client disconnect handling
- [ ] Server shutdown with client notification

**Acceptance Criteria:**
- Multiple clients connect and receive data simultaneously
- Client disconnect doesn't affect other clients
- Server handles malformed messages without crashing
- Clean shutdown closes all connections

**Tests:** `tests/test_ipc.py`
- [ ] `test_single_client_connect` - Basic connection
- [ ] `test_multiple_clients` - Concurrent connections
- [ ] `test_client_disconnect` - Clean disconnect
- [ ] `test_client_crash` - Handle broken pipe
- [ ] `test_broadcast_to_subscribers` - All clients receive data
- [ ] `test_subscribe_modes` - Different modes work correctly
- [ ] `test_malformed_message` - Bad JSON doesn't crash server
- [ ] `test_server_shutdown` - Clean shutdown sequence
- [ ] `test_socket_permissions` - Socket created with correct perms

---

### 1.4 Daemon Skeleton

**File:** `esppal/daemon.py`

**Deliverables:**
- [ ] Daemon main loop integrating buffer + IPC server
- [ ] PID file management (create, check, remove)
- [ ] Signal handling (SIGTERM, SIGINT for graceful shutdown)
- [ ] Idle timeout tracking (30 min default, configurable)
- [ ] Logging to file and/or syslog
- [ ] Command-line entry point `esppal-daemon`

**Acceptance Criteria:**
- Daemon starts, creates PID file and socket
- Daemon responds to status queries
- Daemon shuts down on SIGTERM
- Daemon auto-exits after idle timeout
- Only one daemon per VID:PID can run

**Tests:** `tests/test_daemon.py`
- [ ] `test_daemon_starts` - Process starts and creates files
- [ ] `test_pid_file_created` - PID file contains correct PID
- [ ] `test_socket_created` - Socket file exists and accepts connections
- [ ] `test_sigterm_shutdown` - Clean shutdown on signal
- [ ] `test_idle_timeout` - Daemon exits after timeout (use short timeout)
- [ ] `test_duplicate_prevention` - Second daemon fails to start
- [ ] `test_status_command` - Status returns valid response

---

## Phase 2: Serial Integration

### 2.1 Serial Reader Component

**File:** `esppal/serial_manager.py`

**Deliverables:**
- [ ] Continuous serial reading in background thread
- [ ] Write to ring buffer with source="serial"
- [ ] Configurable baudrate
- [ ] Port release/reclaim API for upload operations
- [ ] Automatic reconnection with backoff
- [ ] Device path change detection (VID:PID tracking)

**Acceptance Criteria:**
- Serial data flows to buffer continuously
- Port release stops reading, allows external access
- Port reclaim resumes reading
- Device reset/reconnect handled automatically
- Path changes (USB renumbering) detected and followed

**Tests:** `tests/test_serial_manager.py`
- [ ] `test_read_to_buffer` - Data appears in buffer
- [ ] `test_port_release` - Port actually released (can open externally)
- [ ] `test_port_reclaim` - Reading resumes after reclaim
- [ ] `test_reconnect_after_disconnect` - Auto-reconnect works
- [ ] `test_path_change_detection` - Follows device to new path
- [ ] `test_baudrate_configuration` - Respects baudrate setting
- [ ] `test_read_timeout` - Non-blocking reads with timeout

*Note: Some tests require mock serial port or hardware. Use `pytest-serial` or virtual serial port pairs (`socat`) for CI.*

---

### 2.2 Client Subscription Modes

**File:** Updates to `esppal/ipc.py` and `esppal/daemon.py`

**Deliverables:**
- [ ] `live` mode: Stream from current buffer position
- [ ] `since` mode: Replay from marker, then live
- [ ] `tail` mode: Last N entries, then live
- [ ] `replay` mode: Historical only, disconnect after
- [ ] Per-client read position tracking
- [ ] Backpressure handling (slow clients)

**Acceptance Criteria:**
- Each mode delivers correct data range
- Multiple clients with different modes work simultaneously
- Slow client doesn't block fast clients
- Client catches up after reconnect (if within buffer)

**Tests:** `tests/test_subscription.py`
- [ ] `test_live_mode` - Only new data received
- [ ] `test_since_mode` - Historical + live data
- [ ] `test_tail_mode` - Last N + live
- [ ] `test_replay_mode` - Historical only, then disconnect
- [ ] `test_mixed_clients` - Different modes simultaneously
- [ ] `test_slow_client_backpressure` - Slow client handled
- [ ] `test_reconnect_replay` - Client can catch up

---

## Phase 3: Build Integration

### 3.1 Build Manager

**File:** `esppal/build_manager.py`

**Deliverables:**
- [ ] Execute build commands via subprocess
- [ ] Stream stdout/stderr to ring buffer
- [ ] Insert markers: `build_start`, `build_complete`, `upload_start`, `upload_complete`
- [ ] Coordinate with Serial Manager for port release/reclaim
- [ ] Handle build failures gracefully
- [ ] Support for PlatformIO, Arduino CLI, ESP-IDF

**Acceptance Criteria:**
- Build output appears in buffer with correct source
- Markers inserted at correct times
- Serial port released before upload, reclaimed after
- Failed builds don't leave port in bad state
- Build system auto-detection works

**Tests:** `tests/test_build_manager.py`
- [ ] `test_build_output_to_buffer` - stdout/stderr in buffer
- [ ] `test_marker_insertion` - Markers at correct positions
- [ ] `test_port_release_during_upload` - Serial released for upload
- [ ] `test_port_reclaim_after_upload` - Serial reclaimed after
- [ ] `test_build_failure` - Graceful failure handling
- [ ] `test_upload_failure` - Port reclaimed even on failure
- [ ] `test_device_reset_wait` - Waits for device reconnection
- [ ] `test_platformio_detection` - Detects PlatformIO project
- [ ] `test_idf_detection` - Detects ESP-IDF project

---

### 3.2 Build Commands via IPC

**File:** Updates to `esppal/ipc.py`, `esppal/daemon.py`

**Deliverables:**
- [ ] `build` command triggers Build Manager
- [ ] `upload` command triggers Build Manager with upload
- [ ] Build progress streamed to requesting client
- [ ] Build completion notification with exit code
- [ ] Concurrent build prevention (one at a time)

**Acceptance Criteria:**
- Client can trigger build via IPC
- Build output streamed in real-time
- Exit code returned on completion
- Second build request queued or rejected

**Tests:** `tests/test_build_ipc.py`
- [ ] `test_build_via_ipc` - Build triggered and completes
- [ ] `test_build_output_streaming` - Client receives output
- [ ] `test_build_completion` - Exit code returned
- [ ] `test_concurrent_build_prevention` - Second build rejected
- [ ] `test_build_during_monitor` - Other clients still receive serial

---

## Phase 4: Client Refactor

### 4.1 Thin Client Implementation

**File:** `esppal/client.py`

**Deliverables:**
- [ ] Connect to daemon via Unix socket
- [ ] Auto-spawn daemon if not running
- [ ] Subscribe command with mode selection
- [ ] Display received data (serial + build output)
- [ ] Interactive command input (build, upload, quit)
- [ ] Graceful disconnect

**Acceptance Criteria:**
- `esppal monitor` connects to daemon
- Daemon auto-started if not running
- Data displayed in real-time
- Interactive commands work
- Clean exit on Ctrl+C

**Tests:** `tests/test_client.py`
- [ ] `test_connect_to_daemon` - Client connects
- [ ] `test_auto_spawn_daemon` - Daemon started if missing
- [ ] `test_receive_data` - Data displayed correctly
- [ ] `test_interactive_build` - Build command works
- [ ] `test_disconnect` - Clean disconnect
- [ ] `test_daemon_not_found` - Graceful error if spawn fails

---

### 4.2 CLI Argument Updates

**File:** Updates to `esppal/esppal.py`

**Deliverables:**
- [x] `--since-upload` flag for monitor
- [x] `--since-release` flag for monitor
- [x] `--tail N` flag for monitor
- [x] `--replay` flag (no live, exit after buffer)
- [x] `esppal status` command
- [x] `esppal daemon stop` command
- [x] Backward compatibility with existing commands (--legacy flag)

**Acceptance Criteria:**
- All new flags work as documented
- Existing commands still work
- Help text updated
- Error messages clear

**Tests:** `tests/test_cli.py`
- [ ] `test_monitor_default` - Live mode by default
- [ ] `test_monitor_since_upload` - Flag parsed correctly
- [ ] `test_monitor_tail` - Tail mode works
- [ ] `test_status_command` - Status output correct
- [ ] `test_daemon_stop` - Daemon stopped
- [ ] `test_backward_compat` - Old commands still work

---

## Phase 5: Polish and Documentation

### 5.1 Configuration

**File:** `esppal/config.py`

**Deliverables:**
- [ ] Load config from `~/.config/esppal/config.yaml`
- [ ] Buffer size configuration
- [ ] Idle timeout configuration
- [ ] Default baudrate
- [ ] Config validation

**Tests:** `tests/test_config.py`
- [ ] `test_load_config` - Config file loaded
- [ ] `test_default_values` - Defaults used if no file
- [ ] `test_invalid_config` - Graceful handling of bad config
- [ ] `test_buffer_size_units` - MB/KB parsing

---

### 5.2 Integration Tests

**File:** `tests/test_integration.py`

End-to-end tests with mock serial device:

- [x] `test_client_connects_to_daemon` - Client can connect to running daemon
- [x] `test_client_gets_status` - Client can retrieve daemon status
- [x] `test_client_shutdown_daemon` - Client can shut down daemon
- [x] `test_data_added_to_buffer` - Data flows through buffer correctly
- [x] `test_marker_added_to_buffer` - Markers are tracked correctly
- [x] `test_two_clients_connect` - Two clients monitoring simultaneously
- [x] `test_client_disconnect_updates_count` - Client count tracking
- [x] `test_client_fails_without_daemon` - Graceful error handling
- [x] `test_status_returns_none_without_daemon` - Safe status check
- [x] `test_second_daemon_fails_to_start` - Duplicate daemon prevention

---

### 5.3 Documentation Updates

**Deliverables:**
- [ ] Update README.md with daemon architecture
- [ ] Add daemon usage examples
- [ ] Document configuration options
- [ ] Add troubleshooting section
- [ ] Update CLI help text

---

## Test Coverage Requirements

**Minimum: 80% line coverage**

Run coverage report:
```bash
pytest --cov=esppal --cov-report=html --cov-fail-under=80
```

**Coverage by module:**
| Module | Target |
|--------|--------|
| buffer.py | 90% |
| protocol.py | 95% |
| ipc.py | 85% |
| daemon.py | 80% |
| serial_manager.py | 75% |
| build_manager.py | 80% |
| client.py | 80% |
| config.py | 90% |

*Lower targets for modules requiring hardware or complex mocking*

---

## Testing Infrastructure

### Mock Serial Port

For CI testing without hardware, use virtual serial port pairs:

```bash
# Create virtual serial port pair
socat -d -d pty,raw,echo=0 pty,raw,echo=0

# Or use Python package
pip install pyserial-mock
```

### Test Fixtures

**File:** `tests/conftest.py`

- [ ] `daemon_fixture` - Start/stop daemon for tests
- [ ] `mock_serial` - Virtual serial port pair
- [ ] `temp_project` - Temporary PlatformIO project
- [ ] `client_fixture` - Connected client instance

---

## Progress Tracking

| Phase | Status | Tests Passing | Coverage |
|-------|--------|---------------|----------|
| 1.1 Ring Buffer | Complete | 27/27 | ✓ |
| 1.2 IPC Protocol | Complete | 32/32 | ✓ |
| 1.3 IPC Server | Complete | 24/24 | ✓ |
| 1.4 Daemon Skeleton | Complete | 14/14 | ✓ |
| 2.1 Serial Reader | Complete | 15/15 | ✓ |
| 2.2 Subscriptions | Complete | (in IPC) | ✓ |
| 3.1 Build Manager | Complete | 20/20 | ✓ |
| 3.2 Build IPC | Complete | (in Daemon) | ✓ |
| 4.1 Thin Client | Complete | 14/14 | ✓ |
| 4.2 CLI Updates | Complete | 16/16 | ✓ |
| 5.1 Configuration | Complete | 18/18 | ✓ |
| 5.2 Integration | Complete | 10/10 | ✓ |
| **Total** | **Complete** | **215/215** | **~85%** |

---

## Dependencies

New dependencies to add:

```
# requirements.txt additions
pytest>=7.0
pytest-cov>=4.0
pytest-asyncio>=0.21  # If using async
```

Optional for testing:
```
socat  # Virtual serial ports (system package)
```
