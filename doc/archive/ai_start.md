# ESPal AI Quick Reference

esppal is a tool to make uploading to esp32 and monitoring the esp32 convenient
for AI. It is a client server architecture. The server is run by the first run
of the client. The esppal tool is in the PATH:

/home/jem/bin/esppal -> /home/jem/development/esppal/esppal-client-server.sh

esppal manages log files so that there is a consistent link to the same file.
The esppal tool issues commands to the server. Whenever an upload command is
issued the esppal stops monitoring, and resumes montoring once the upload
has finished.

1. When "esppal build" is issued "esppal status" can be used to identify when
the build finishes.
2. When "esppal upload" is called, it returns the current time. 
3. Do a head -n 5 .../monitor.log && tail -n 20 .../monitor.log. The first line
   of the file contains a timestamp which can be compared to make sure the log
   is actually related to the curent upload. If the date in the header of the
   monitor.log file is before the current time, then we can inspect the
   upload.log and build.log files (in that order) to understand what has
   failed.


## Essential Commands
```bash
esppal list                 # List ESP32 devices
esppal monitor              # Start serial monitor
esppal build                # Build project
esppal upload               # Upload firmware
esppal run                  # Build + Upload
esppal clean                # Clean build files
esppal status               # Check server status
esppal quit                 # Stop server
```
## Log File Reference

| Operation | Log File Path |
|-----------|--------------|
| System Debug | `/tmp/esppal.log` |
| Build Output | `/home/jem/development/esppal/ESPal/logs/build/build.log` |
| Upload Output | `/home/jem/development/esppal/ESPal/logs/build/upload.log` |
| Clean Output | `/home/jem/development/esppal/ESPal/logs/build/clean.log` |
| Monitor Output | `/home/jem/development/esppal/ESPal/logs/monitor/monitor.log` |
| All Build Logs | `/home/jem/development/esppal/ESPal/logs/build/` |
| All Monitor Logs | `/home/jem/development/esppal/ESPal/logs/monitor/` |

## Important Notes for AI

1. **Always use `tail -f` for real-time monitoring**, not `cat` or reading entire files
2. **Use `tail -n <number>` for checking recent entries** without reading whole logs
3. **Check project directory** before running commands
4. **Use `--force-new` flag** when dealing with stuck servers
5. **Monitor specific log files** for each operation type
6. **Clean up with `esppal quit`** when session is complete
