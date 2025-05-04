#!/bin/bash
# ESPal wrapper script

# Path to the virtual environment
#
VENV_PATH="/home/jem/development/espal/espal-env"
ESPAL_PATH="/home/jem/development/espal/ESPal"

# Check if virtual environment exists
if [ ! -d "$VENV_PATH" ]; then
    echo "Error: Virtual environment not found at $VENV_PATH"
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_PATH"
    
    # Install ESPal in the new environment
    echo "Installing ESPal..."
    "$VENV_PATH/bin/python3" -m pip install -e "$ESPAL_PATH"
elif [ ! -f "$VENV_PATH/bin/espal" ]; then
    # If espal executable doesn't exist, reinstall
    echo "Reinstalling ESPal..."
    "$VENV_PATH/bin/python3" -m pip install -e "$ESPAL_PATH"
fi

# Run the command with the activated environment
"$VENV_PATH/bin/espal" "$@"

# Exit with the same status as the espal command
exit $?
