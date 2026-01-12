# ESPal Implementation Plan

## Phase 1: Core Missing Commands (Immediate)

### 1. Run Command Implementation
```python
# In _handle_command:
elif cmd_type == 'run':
    # Run build then upload
    # Check for build success before upload
    # Report both statuses
```

### 2. Clean Command in Client-Server
```python
# In _handle_command:
elif cmd_type == 'clean':
    # Similar to build command
    # Execute clean operation
```

## Phase 2: Client Monitoring Support

### Current Issue
- Client reports "Monitoring via client is not yet supported"
- Requires architectural change to stream serial data

### Solution Approach
1. Add streaming protocol to client-server communication
2. Implement monitor data forwarding from server to client
3. Handle client disconnection without stopping monitor
4. Add monitor attach/detach capability

## Phase 3: File Management

### Requirements from Project Overview
- Track firmware build artifacts
- Create standardized symlinks to latest versions
- Manage build history

### Implementation
1. After successful build, scan for output files (.bin, .elf)
2. Copy to organized directory structure
3. Create/update symlinks for latest versions
4. Maintain build metadata file

## Phase 4: Build System Commands

### Add Missing Commands
- `esppal platformio <env> <command>`
- `esppal arduino <board> <command>`  
- `esppal espidf <command>`

### Implementation Notes
- Pass through to respective build systems
- Handle environment/board specifications
- Maintain compatibility with existing build detection

## Timeline Estimate

1. **Week 1**: Implement run and clean commands
2. **Week 2**: Client monitoring support 
3. **Week 3**: File management system
4. **Week 4**: Build system commands

## Success Criteria

- All commands from production version available
- Seamless monitor-upload-monitor workflow
- Automated file management
- Full build system support
