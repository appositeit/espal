# ESPal Cleanup Plan

## Files to Remove (Non-Client-Server Version)

### Core ESPal Files (Production Version)
1. `/home/jem/development/esppal/ESPal/esppal/esppal.py` - Main production version
2. `/home/jem/development/esppal/esppal-wrapper.sh` - Virtual environment wrapper for production

### Files to Keep (Client-Server Version)
1. `/home/jem/development/esppal/ESPal/esppal/esppal_fixed_with_logging.py` - Client-server implementation
2. `/home/jem/development/esppal/esppal-client-server.sh` - Client-server wrapper script
3. `/home/jem/development/esppal/ESPal/esppal/esppal_fixed.py` - Just redirects to logging version

### Shared Files to Keep
1. `/home/jem/development/esppal/ESPal/esppal/builder.py`
2. `/home/jem/development/esppal/ESPal/esppal/builder_with_logging.py`
3. `/home/jem/development/esppal/ESPal/esppal/configparser.py`
4. `/home/jem/development/esppal/ESPal/esppal/device.py`
5. `/home/jem/development/esppal/ESPal/esppal/monitor.py`

### Test Files to Update
- Update test scripts to use client-server version
- Remove references to production version

### Configuration Changes Needed
1. Update `/home/jem/development/esppal/ESPal/esppal-cli.py` to import client-server version
2. Update setup.py if needed
3. Update symlinks in `/home/jem/bin/`
