#!/usr/bin/env python3
"""
File management system for ESPal
Tracks firmware files, creates symlinks, manages build history
"""

import os
import shutil
import json
import time
import hashlib
from datetime import datetime
import glob

class FirmwareManager:
    """Manages firmware files and build artifacts"""
    
    def __init__(self, base_dir=None):
        self.base_dir = base_dir or os.path.expanduser("~/.espal/firmware")
        self.builds_dir = os.path.join(self.base_dir, "builds")
        self.latest_dir = os.path.join(self.base_dir, "latest")
        self.metadata_file = os.path.join(self.base_dir, "build_history.json")
        
        # Create directories
        os.makedirs(self.builds_dir, exist_ok=True)
        os.makedirs(self.latest_dir, exist_ok=True)
        
        # Load metadata
        self.metadata = self._load_metadata()
        
    def _load_metadata(self):
        """Load build history metadata"""
        if os.path.exists(self.metadata_file):
            try:
                with open(self.metadata_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return {'builds': []}
        return {'builds': []}
        
    def _save_metadata(self):
        """Save build history metadata"""
        try:
            with open(self.metadata_file, 'w') as f:
                json.dump(self.metadata, f, indent=2)
        except Exception as e:
            print(f"Error saving metadata: {e}")
            
    def _calculate_hash(self, filepath):
        """Calculate SHA256 hash of a file"""
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
        
    def process_build_artifacts(self, project_dir, build_type="platformio", environment=None):
        """Process build artifacts after successful build"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        build_id = f"{build_type}_{environment}_{timestamp}" if environment else f"{build_type}_{timestamp}"
        build_dir = os.path.join(self.builds_dir, build_id)
        os.makedirs(build_dir, exist_ok=True)
        
        artifacts = []
        
        # Find build artifacts based on build system
        if build_type == "platformio":
            # PlatformIO artifacts
            pio_build_dir = os.path.join(project_dir, ".pio", "build", environment) if environment else None
            if pio_build_dir and os.path.exists(pio_build_dir):
                # Look for firmware files
                patterns = ["*.bin", "*.elf", "firmware.*"]
                for pattern in patterns:
                    for file_path in glob.glob(os.path.join(pio_build_dir, pattern)):
                        artifacts.append(self._copy_artifact(file_path, build_dir))
                        
        elif build_type == "arduino":
            # Arduino artifacts - typically in build directory
            arduino_build_dir = os.path.join(project_dir, "build")
            if os.path.exists(arduino_build_dir):
                patterns = ["*.bin", "*.elf", "*.hex"]
                for pattern in patterns:
                    for file_path in glob.glob(os.path.join(arduino_build_dir, pattern)):
                        artifacts.append(self._copy_artifact(file_path, build_dir))
                        
        elif build_type == "espidf":
            # ESP-IDF artifacts
            idf_build_dir = os.path.join(project_dir, "build")
            if os.path.exists(idf_build_dir):
                patterns = ["*.bin", "*.elf", "bootloader/*.bin", "partition_table/*.bin"]
                for pattern in patterns:
                    for file_path in glob.glob(os.path.join(idf_build_dir, pattern)):
                        artifacts.append(self._copy_artifact(file_path, build_dir))
        
        # Create build metadata
        build_info = {
            'id': build_id,
            'timestamp': timestamp,
            'build_type': build_type,
            'environment': environment,
            'project_dir': project_dir,
            'artifacts': artifacts,
            'success': True
        }
        
        # Update metadata
        self.metadata['builds'].append(build_info)
        self._save_metadata()
        
        # Update latest symlinks
        self._update_latest_links(artifacts)
        
        return build_info
        
    def _copy_artifact(self, source_path, dest_dir):
        """Copy an artifact file and return metadata"""
        filename = os.path.basename(source_path)
        dest_path = os.path.join(dest_dir, filename)
        
        shutil.copy2(source_path, dest_path)
        
        # Calculate hash
        file_hash = self._calculate_hash(dest_path)
        
        return {
            'filename': filename,
            'path': dest_path,
            'size': os.path.getsize(dest_path),
            'hash': file_hash,
            'type': self._determine_file_type(filename)
        }
        
    def _determine_file_type(self, filename):
        """Determine the type of firmware file"""
        ext = os.path.splitext(filename)[1].lower()
        if ext == '.bin':
            if 'bootloader' in filename.lower():
                return 'bootloader'
            elif 'partition' in filename.lower():
                return 'partition_table'
            else:
                return 'firmware'
        elif ext == '.elf':
            return 'debug'
        elif ext == '.hex':
            return 'hex'
        else:
            return 'unknown'
            
    def _update_latest_links(self, artifacts):
        """Update symlinks to latest firmware files"""
        for artifact in artifacts:
            link_name = f"latest_{artifact['type']}{os.path.splitext(artifact['filename'])[1]}"
            link_path = os.path.join(self.latest_dir, link_name)
            
            # Remove existing symlink if it exists
            if os.path.exists(link_path) or os.path.islink(link_path):
                os.remove(link_path)
                
            # Create new symlink
            os.symlink(artifact['path'], link_path)
            
    def get_latest_firmware(self, file_type='firmware'):
        """Get path to latest firmware file of specified type"""
        link_name = f"latest_{file_type}.bin"
        link_path = os.path.join(self.latest_dir, link_name)
        
        if os.path.exists(link_path):
            return os.path.realpath(link_path)
        return None
        
    def get_build_history(self, limit=10):
        """Get recent build history"""
        builds = self.metadata.get('builds', [])
        return sorted(builds, key=lambda x: x['timestamp'], reverse=True)[:limit]
        
    def cleanup_old_builds(self, keep_count=10):
        """Remove old build artifacts, keeping the most recent ones"""
        builds = sorted(self.metadata.get('builds', []), 
                       key=lambda x: x['timestamp'], 
                       reverse=True)
        
        if len(builds) <= keep_count:
            return
            
        # Remove old builds
        for build in builds[keep_count:]:
            build_dir = os.path.dirname(build['artifacts'][0]['path']) if build['artifacts'] else None
            if build_dir and os.path.exists(build_dir):
                shutil.rmtree(build_dir)
                
        # Update metadata
        self.metadata['builds'] = builds[:keep_count]
        self._save_metadata()

# Integration with ESPal - add to build completion callback:

def _build_completed_with_file_management(self, exit_code):
    """Enhanced build completion handler with file management"""
    self.is_building = False
    
    # If build was successful, process artifacts
    if exit_code == 0 and hasattr(self, 'firmware_manager'):
        try:
            build_info = self.firmware_manager.process_build_artifacts(
                self.project_dir,
                self.build_system,
                self.config.get_default_environment() if self.config else None
            )
            self.logger.info(f"Build artifacts processed: {len(build_info['artifacts'])} files")
            
            # Cleanup old builds
            self.firmware_manager.cleanup_old_builds()
            
        except Exception as e:
            self.logger.error(f"Error processing build artifacts: {e}")
    
    # Continue with existing completion logic...
    if self.reset_pending and not self.is_monitoring:
        # ... existing code ...
