#!/bin/bash
# Create DMG installer for WisperFlow Local on macOS

set -e  # Exit on any error

echo "========================================"
echo "WisperFlow Local - DMG Installer Creator"
echo "========================================"
echo

# Check if the app bundle exists
if [ ! -d "dist/WisperFlow.app" ]; then
    echo "ERROR: WisperFlow.app not found in dist/"
    echo "Please run build_macos.sh first"
    exit 1
fi

# Check if create-dmg is installed
if ! command -v create-dmg &> /dev/null; then
    echo "Installing create-dmg..."
    if command -v brew &> /dev/null; then
        brew install create-dmg
    else
        echo "ERROR: Homebrew not found. Please install create-dmg manually:"
        echo "  brew install create-dmg"
        echo "  or visit: https://github.com/create-dmg/create-dmg"
        exit 1
    fi
fi

# Create DMG
echo "Creating DMG installer..."

# Remove existing DMG if it exists
rm -f "WisperFlow-macOS.dmg"

# Create the DMG
create-dmg \
    --volname "WisperFlow Local" \
    --volicon "assets/icon.icns" \
    --window-pos 200 120 \
    --window-size 800 400 \
    --icon-size 100 \
    --icon "WisperFlow.app" 200 190 \
    --hide-extension "WisperFlow.app" \
    --app-drop-link 600 185 \
    --background "assets/dmg_background.png" \
    "WisperFlow-macOS.dmg" \
    "dist/"

if [ $? -eq 0 ]; then
    echo
    echo "========================================"
    echo "DMG created: WisperFlow-macOS.dmg"
    echo "========================================"
    echo
    echo "The installer is ready for distribution!"
else
    echo "ERROR: Failed to create DMG"
    exit 1
fi