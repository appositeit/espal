## Important Notes for AI

1. **Always use `tail -f` for real-time monitoring**, not `cat` or reading entire files
2. **Use `tail -n <number>` for checking recent entries** without reading whole logs
3. **Check project directory** before running commands
4. **Use `--force-new` flag** when dealing with stuck servers
5. **Monitor specific log files** for each operation type
6. **Clean up with `espal quit`** when session is complete

## Log File Reference

| Operation | Log File Path |
|-----------|--------------|
| System Debug | `/tmp/espal.log` |
| Build Output | `/home/jem/development/espal/ESPal/logs/build/build.log` |
| Upload Output | `/home/jem/development/espal/ESPal/logs/build/upload.log` |
| Clean Output | `/home/jem/development/espal/ESPal/logs/build/clean.log` |
| Monitor Output | `/home/jem/development/espal/ESPal/logs/monitor/monitor.log` |
| All Build Logs | `/home/jem/development/espal/ESPal/logs/build/` |
| All Monitor Logs | `/home/jem/development/espal/ESPal/logs/monitor/` |
# ESPal AI Quick Reference

## Essential Commands
```bash
espal list                  # List ESP32 devices
espal monitor              # Start serial monitor
espal build                # Build project
espal upload               # Upload firmware
espal run                  # Build + Upload
espal clean                # Clean build files
espal status               # Check server status
espal quit                 # Stop server
```

