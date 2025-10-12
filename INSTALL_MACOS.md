# WisperFlow Local - macOS Installation Guide

This guide will help you install and run WisperFlow Local on macOS.

## System Requirements

- **macOS**: 10.13 (High Sierra) or later
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2-5GB for Whisper models
- **Microphone**: Any audio input device

## Installation Methods

### Method 1: Pre-built Application (Recommended)

1. **Download the DMG file**:
   - Download `WisperFlow-macOS.dmg` from the releases page

2. **Install the application**:
   ```bash
   # Mount the DMG
   open WisperFlow-macOS.dmg
   
   # Drag WisperFlow.app to Applications folder
   # Or copy via command line:
   cp -r "/Volumes/WisperFlow Local/WisperFlow.app" /Applications/
   ```

3. **Grant permissions**:
   - First launch: Right-click → "Open" (to bypass Gatekeeper)
   - Grant microphone access when prompted
   - Allow network access for model downloads

4. **Launch**:
   ```bash
   open /Applications/WisperFlow.app
   ```

### Method 2: Build from Source

1. **Install Prerequisites**:
   ```bash
   # Install Homebrew (if not already installed)
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   
   # Install Python 3
   brew install python
   
   # Install Xcode Command Line Tools
   xcode-select --install
   ```

2. **Clone and Setup**:
   ```bash
   # Clone the repository
   git clone <repository-url>
   cd wisperflow-local
   
   # Make scripts executable
   chmod +x launch_wisperflow_macos.sh
   chmod +x build_macos.sh
   chmod +x create_dmg.sh
   ```

3. **Run from Source**:
   ```bash
   # Launch directly (will setup virtual environment)
   ./launch_wisperflow_macos.sh
   ```

4. **Build Application Bundle** (Optional):
   ```bash
   # Build standalone app
   ./build_macos.sh
   
   # Create DMG installer
   brew install create-dmg
   ./create_dmg.sh
   ```

## macOS-Specific Features

### System Tray Integration
- WisperFlow appears in the menu bar (system tray)
- Right-click the icon for quick actions
- Global hotkeys work system-wide

### Audio Device Support
- Automatic detection of built-in microphone
- Support for USB and Bluetooth audio devices
- CoreAudio integration for low-latency recording

### File Association
- Drag and drop audio files onto the app
- Support for all common audio formats
- Integration with Finder

## Troubleshooting

### Permission Issues

**Microphone Access Denied**:
```bash
# Check microphone permissions
System Preferences → Security & Privacy → Privacy → Microphone
# Enable access for WisperFlow
```

**App Won't Open (Gatekeeper)**:
```bash
# Remove quarantine attribute
xattr -d com.apple.quarantine /Applications/WisperFlow.app

# Or right-click → Open on first launch
```

### Audio Issues

**No Audio Devices Detected**:
```bash
# Check audio devices
system_profiler SPAudioDataType

# Reset Core Audio (if needed)
sudo killall coreaudiod
```

**Recording Not Working**:
- Check microphone permissions in System Preferences
- Try different audio devices in WisperFlow settings
- Restart the application

### Performance Issues

**Slow Transcription**:
- Use smaller Whisper model (base instead of large)
- Close other applications to free up RAM
- Check Activity Monitor for CPU usage

**High Memory Usage**:
- Use base or small Whisper model
- Restart app periodically for long sessions
- Monitor memory in Activity Monitor

### Global Hotkeys Not Working

**Hotkeys Don't Respond**:
```bash
# Grant accessibility permissions
System Preferences → Security & Privacy → Privacy → Accessibility
# Add WisperFlow to the list
```

**Administrator Privileges Required**:
- Some global hotkey features may require admin access
- You can disable global hotkeys in settings if needed

## Building from Source (Advanced)

### Development Setup

1. **Setup Development Environment**:
   ```bash
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   pip install -r requirements-macos.txt
   ```

2. **Run in Development Mode**:
   ```bash
   cd src
   python3 main.py
   ```

3. **Build Distribution**:
   ```bash
   # Build app bundle
   ./build_macos.sh
   
   # Test the built app
   open dist/WisperFlow.app
   
   # Create installer
   ./create_dmg.sh
   ```

### Code Signing (For Distribution)

```bash
# Sign the application (requires Apple Developer account)
codesign --force --deep --sign "Developer ID Application: Your Name" dist/WisperFlow.app

# Verify signature
codesign --verify --verbose dist/WisperFlow.app

# Notarize for distribution (requires Apple Developer account)
xcrun notarytool submit WisperFlow-macOS.dmg --keychain-profile "notarytool-profile" --wait
```

## Uninstallation

### Remove Application
```bash
# Remove app
rm -rf /Applications/WisperFlow.app

# Remove user data (optional)
rm -rf ~/Library/Application\ Support/WisperFlow
rm -rf ~/.wisperflow
```

### Clean Up Dependencies
```bash
# If installed via Homebrew
brew uninstall python  # Only if not needed by other apps

# Remove virtual environment (if built from source)
rm -rf venv
```

## Support

For macOS-specific issues:
1. Check the troubleshooting section above
2. Review system requirements
3. Check Console.app for error messages
4. Report issues with system information:
   ```bash
   # Get system info
   sw_vers
   python3 --version
   system_profiler SPHardwareDataType
   ```

## Performance Tips

1. **Optimize for your Mac**:
   - Use base model on older Macs (2015 and earlier)
   - Use small/medium model on newer Macs
   - Large model requires 8GB+ RAM

2. **Audio Quality**:
   - Use external microphone for better accuracy
   - Record in quiet environment
   - Speak clearly and at normal pace

3. **Battery Life** (MacBooks):
   - Use smaller models to reduce CPU usage
   - Close app when not in use
   - Disable global hotkeys if not needed