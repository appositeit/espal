#!/usr/bin/env python3
"""
Implementation of client-based monitoring for ESPal
This enables monitoring through the client connection instead of requiring --force-new
"""

import json
import threading
import queue
import time

# Add to ESPalServer class:

class MonitorStreamHandler:
    """Handles streaming monitor data to clients"""
    
    def __init__(self, server):
        self.server = server
        self.clients = {}  # client_id -> queue
        self.client_lock = threading.Lock()
        self.running = True
        
    def add_client(self, client_id):
        """Add a client for monitor streaming"""
        with self.client_lock:
            self.clients[client_id] = queue.Queue()
            
    def remove_client(self, client_id):
        """Remove a client from monitor streaming"""
        with self.client_lock:
            if client_id in self.clients:
                del self.clients[client_id]
                
    def broadcast_data(self, data):
        """Send monitor data to all connected clients"""
        with self.client_lock:
            for client_id, client_queue in self.clients.items():
                try:
                    client_queue.put_nowait(data)
                except queue.Full:
                    # Client is not reading fast enough, skip
                    pass
                    
    def get_client_data(self, client_id, timeout=0.1):
        """Get data for a specific client"""
        with self.client_lock:
            if client_id not in self.clients:
                return None
                
        try:
            return self.clients[client_id].get(timeout=timeout)
        except queue.Empty:
            return None

# Modify _handle_command to support monitor streaming:

def _handle_command_monitor_additions(self, command):
    """Additional monitor-related command handlers"""
    cmd_type = command.get('type')
    
    if cmd_type == 'monitor_start':
        # Start monitoring if not already running
        if self.espal.is_monitoring:
            # Already monitoring, just add client to stream
            client_id = command.get('client_id')
            if client_id:
                self.monitor_stream.add_client(client_id)
                return {'success': True, 'message': 'Added to monitor stream', 'client_id': client_id}
            else:
                return {'success': False, 'error': 'No client_id provided'}
        else:
            # Start monitoring
            baudrate = command.get('baudrate')
            if self.espal.start_monitor(baudrate):
                client_id = command.get('client_id')
                if client_id:
                    self.monitor_stream.add_client(client_id)
                return {'success': True, 'message': 'Monitor started', 'client_id': client_id}
            else:
                return {'success': False, 'error': 'Failed to start monitor'}
    
    elif cmd_type == 'monitor_stop':
        # Stop monitoring for a client
        client_id = command.get('client_id')
        if client_id:
            self.monitor_stream.remove_client(client_id)
            
            # If no more clients, stop monitor
            if not self.monitor_stream.clients and self.espal.is_monitoring:
                self.espal.stop_monitor()
                
            return {'success': True, 'message': 'Client removed from monitor'}
        else:
            return {'success': False, 'error': 'No client_id provided'}
    
    elif cmd_type == 'monitor_read':
        # Read monitor data for a client
        client_id = command.get('client_id')
        if not client_id:
            return {'success': False, 'error': 'No client_id provided'}
            
        data = self.monitor_stream.get_client_data(client_id)
        if data:
            return {'success': True, 'data': data}
        else:
            return {'success': True, 'data': None}  # No data available
    
    elif cmd_type == 'monitor_write':
        # Write data to the monitor (send to device)
        data = command.get('data')
        if not data:
            return {'success': False, 'error': 'No data provided'}
            
        if self.espal.is_monitoring and self.espal.monitor:
            try:
                self.espal.monitor.write(data.encode())
                return {'success': True, 'message': 'Data sent to device'}
            except Exception as e:
                return {'success': False, 'error': str(e)}
        else:
            return {'success': False, 'error': 'Monitor not running'}

# Client-side monitor implementation:

class ClientMonitor:
    """Client-side monitor that connects to server"""
    
    def __init__(self, client_id=None):
        self.client_id = client_id or f"client_{int(time.time()*1000)}"
        self.running = False
        self.monitor_thread = None
        
    def start(self, baudrate=None):
        """Start monitoring through server"""
        # Request monitor start
        response = ESPalClient.send_command({
            'type': 'monitor_start',
            'client_id': self.client_id,
            'baudrate': baudrate
        })
        
        if not response.get('success', False):
            print(f"Failed to start monitor: {response.get('error', 'Unknown error')}")
            return False
            
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        
        # Also start input thread
        self.input_thread = threading.Thread(target=self._input_loop)
        self.input_thread.daemon = True
        self.input_thread.start()
        
        return True
        
    def stop(self):
        """Stop monitoring"""
        self.running = False
        
        # Notify server
        ESPalClient.send_command({
            'type': 'monitor_stop',
            'client_id': self.client_id
        })
        
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)
            
    def _monitor_loop(self):
        """Main monitor loop - read data from server"""
        while self.running:
            try:
                response = ESPalClient.send_command({
                    'type': 'monitor_read',
                    'client_id': self.client_id
                })
                
                if response.get('success', False) and response.get('data'):
                    print(response['data'], end='', flush=True)
                    
                time.sleep(0.01)  # Small delay to prevent CPU overuse
                
            except Exception as e:
                print(f"\nMonitor error: {e}")
                self.running = False
                
    def _input_loop(self):
        """Handle user input and send to server"""
        import sys
        
        while self.running:
            try:
                # Read input from user
                char = sys.stdin.read(1)
                
                # Send to server
                response = ESPalClient.send_command({
                    'type': 'monitor_write',
                    'data': char
                })
                
                if not response.get('success', False):
                    print(f"\nFailed to send data: {response.get('error', 'Unknown error')}")
                    
            except KeyboardInterrupt:
                self.running = False
            except Exception as e:
                print(f"\nInput error: {e}")
                self.running = False

# Modify the monitor callback in ESPal class to broadcast data:

def monitor_data_callback(self, data):
    """Callback for monitor data - broadcast to clients"""
    if hasattr(self.server, 'monitor_stream'):
        self.server.monitor_stream.broadcast_data(data)
