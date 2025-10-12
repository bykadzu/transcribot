#!/bin/bash
# Launch script for WisperFlow Local on macOS
# This script sets up the environment and launches the application

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

# Change to the script directory
cd "$SCRIPT_DIR"

echo "Starting WisperFlow Local..."

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher:"
    echo "  brew install python"
    echo "  or download from https://python.org"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/.deps_installed" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    touch venv/.deps_installed
fi

# Set environment variables for macOS
export PYTHONPATH="$SCRIPT_DIR/src:$PYTHONPATH"

# Launch the application
echo "Launching WisperFlow Local..."
cd src
python3 main.py

# Deactivate virtual environment
deactivate