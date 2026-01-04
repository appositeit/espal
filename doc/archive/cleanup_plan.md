# ESPal Cleanup Plan

## Files to Remove (Non-Client-Server Version)

### Core ESPal Files (Production Version)
1. `/home/jem/development/espal/ESPal/espal/espal.py` - Main production version
2. `/home/jem/development/espal/espal-wrapper.sh` - Virtual environment wrapper for production

### Files to Keep (Client-Server Version)
1. `/home/jem/development/espal/ESPal/espal/espal_fixed_with_logging.py` - Client-server implementation
2. `/home/jem/development/espal/espal-client-server.sh` - Client-server wrapper script
3. `/home/jem/development/espal/ESPal/espal/espal_fixed.py` - Just redirects to logging version

### Shared Files to Keep
1. `/home/jem/development/espal/ESPal/espal/builder.py`
2. `/home/jem/development/espal/ESPal/espal/builder_with_logging.py`
3. `/home/jem/development/espal/ESPal/espal/configparser.py`
4. `/home/jem/development/espal/ESPal/espal/device.py`
5. `/home/jem/development/espal/ESPal/espal/monitor.py`

### Test Files to Update
- Update test scripts to use client-server version
- Remove references to production version

### Configuration Changes Needed
1. Update `/home/jem/development/espal/ESPal/espal-cli.py` to import client-server version
2. Update setup.py if needed
3. Update symlinks in `/home/jem/bin/`
