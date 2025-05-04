#!/bin/bash
# ESPal installation script

# Check if running as root
if [ "$EUID" -eq 0 ]; then
  echo "Please don't run as root. ESPal will be installed for the current user."
  exit 1
fi

# Install Python dependencies
echo "Installing Python dependencies..."
pip3 install --user pyserial pyyaml

# Install ESPal in development mode
echo "Installing ESPal..."
pip3 install --user -e .

# Create log directories if they don't exist
mkdir -p ~/bin/ESPal/logs/build
mkdir -p ~/bin/ESPal/logs/monitor

# ~Make the espal-cli.py script executable
chmod +x espal-cli.py

# Add to PATH if not already there
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
  echo "Added ~/.local/bin to PATH in ~/.bashrc"
  
  # Also add to current session
  export PATH="$HOME/.local/bin:$PATH"
fi

echo "ESPal installed successfully!"
echo "Run 'espal list' to see available devices"
echo "Run 'espal monitor' to start monitoring"
