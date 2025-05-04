#!/bin/bash
# ESPal client-server wrapper script

# Path to the virtual environment
VENV_PATH="/home/jem/development/espal/espal-env"
ESPAL_PATH="/home/jem/development/espal/ESPal"

# Check if virtual environment exists
if [ ! -d "$VENV_PATH" ]; then
    echo "Error: Virtual environment not found at $VENV_PATH"
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_PATH"
    
    # Install ESPal in the new environment
    echo "Installing ESPal..."
    "$VENV_PATH/bin/pip" install -e "$ESPAL_PATH"
    
    # Install additional dependencies
    echo "Installing dependencies..."
    "$VENV_PATH/bin/pip" install psutil pyserial
fi

# Create a temporary Python script that properly imports and runs espal_fixed
TEMP_SCRIPT=$(mktemp)
cat > "$TEMP_SCRIPT" << 'EOF'
import sys
import os

# Add ESPal directory to Python path
espal_dir = "/home/jem/development/espal/ESPal"
if espal_dir not in sys.path:
    sys.path.insert(0, espal_dir)

# Now we can import espal modules properly
from espal.espal_fixed import main

if __name__ == "__main__":
    sys.exit(main())
EOF

# Run the Python script with the activated environment
"$VENV_PATH/bin/python" "$TEMP_SCRIPT" "$@"
EXIT_CODE=$?

# Clean up
rm -f "$TEMP_SCRIPT"

# Exit with the same status
exit $EXIT_CODE
