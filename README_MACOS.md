# WisperFlow Local - macOS Version

A privacy-focused desktop transcription application for macOS that provides local, offline audio-to-text conversion using OpenAI's Whisper model.

## 🍎 macOS-Specific Features

- **Native macOS Integration**: Optimized for macOS with proper system integration
- **Menu Bar Support**: System tray icon appears in the macOS menu bar
- **Global Hotkeys**: System-wide keyboard shortcuts (requires accessibility permissions)
- **CoreAudio Support**: Native audio device integration with low latency
- **Drag & Drop**: Full support for dragging audio files from Finder
- **File Associations**: Register WisperFlow to open audio files
- **Retina Display**: High-DPI display support for crisp UI

## 📋 System Requirements

- **macOS**: 10.13 (High Sierra) or later
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended for larger models
- **Storage**: 2-5GB for Whisper models
- **Microphone**: Built-in or external microphone

## 🚀 Quick Start

### Option 1: Pre-built App (Recommended)

1. **Download**: Get `WisperFlow-macOS.dmg` from releases
2. **Install**: Drag WisperFlow.app to Applications folder
3. **Launch**: Right-click → Open (first time only)
4. **Permissions**: Grant microphone access when prompted

### Option 2: Run from Source

```bash
# Clone repository
git clone <repository-url>
cd wisperflow-local

# Make launcher executable
chmod +x launch_wisperflow_macos.sh

# Run (will setup virtual environment automatically)
./launch_wisperflow_macos.sh
```

## 🔧 Installation Guide

### Prerequisites

```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python 3
brew install python

# Install Xcode Command Line Tools
xcode-select --install
```

### Build from Source

```bash
# Install dependencies
pip3 install -r requirements.txt

# Test compatibility
python3 test_macos_compatibility.py

# Build app bundle (optional)
chmod +x build_macos.sh
./build_macos.sh

# Create DMG installer (optional)
brew install create-dmg
chmod +x create_dmg.sh
./create_dmg.sh
```

## 🎯 macOS-Specific Usage

### Menu Bar Integration

- **Icon States**:
  - Gray: Idle/Ready
  - Red: Recording
  - Orange: Processing

- **Menu Actions**:
  - Show/Hide Window
  - Start/Stop Recording
  - Exit Application

### Global Hotkeys

Default shortcuts (customizable in settings):
- `Cmd+Shift+R`: Toggle recording
- `Cmd+Shift+W`: Show/hide window

**Setup Accessibility Permissions**:
1. System Preferences → Security & Privacy
2. Privacy → Accessibility
3. Add WisperFlow to allowed apps

### Audio Devices

Supported devices:
- Built-in Microphone
- USB microphones
- Bluetooth headsets
- Audio interfaces
- AirPods/AirPods Pro

### File Operations

- **Drag & Drop**: Drag audio files from Finder onto WisperFlow
- **Supported Formats**: WAV, MP3, M4A, FLAC, OGG, AAC
- **Export Locations**: Desktop, Documents, or custom folder
- **File Associations**: Open audio files directly with WisperFlow

## 🛠 Troubleshooting

### Common Issues

**App Won't Open**:
```bash
# Remove quarantine (Gatekeeper)
xattr -d com.apple.quarantine /Applications/WisperFlow.app

# Or right-click → Open on first launch
```

**Microphone Not Working**:
1. System Preferences → Security & Privacy → Privacy → Microphone
2. Enable WisperFlow
3. Restart the application

**Global Hotkeys Not Working**:
1. System Preferences → Security & Privacy → Privacy → Accessibility
2. Add WisperFlow to the list
3. Restart the application

**Audio Device Not Detected**:
```bash
# Check available devices
system_profiler SPAudioDataType

# Reset Core Audio (if needed)
sudo killall coreaudiod
```

**Performance Issues**:
- Use smaller Whisper model (base/small)
- Close other applications
- Check Activity Monitor for resource usage

### Error Messages

**"WisperFlow.app is damaged"**:
- Download a fresh copy from official source
- Check file integrity

**"Python not found"**:
```bash
# Install Python via Homebrew
brew install python

# Or download from python.org
```

**"Permission denied"**:
```bash
# Fix permissions
chmod +x launch_wisperflow_macos.sh
chmod +x build_macos.sh
```

## 🔒 Privacy & Security

- **Local Processing**: All transcription happens on your Mac
- **No Network**: No data sent to external servers (after model download)
- **Sandboxing**: App runs in user space with minimal permissions
- **Data Storage**: All data stored locally in `~/Library/Application Support/WisperFlow`

## 🎨 Customization

### Themes
- Light mode
- Dark mode (follows system preference)
- Custom color schemes

### Settings
- Whisper model selection
- Audio device configuration
- Hotkey customization
- Export preferences
- Auto-save options

## 📊 Performance

### Model Recommendations

| Mac Type | Recommended Model | RAM Usage | Speed |
|----------|------------------|-----------|-------|
| MacBook Air (M1/M2) | Small/Medium | 2-4GB | Fast |
| MacBook Pro (M1/M2) | Medium/Large | 4-8GB | Very Fast |
| iMac (Intel) | Base/Small | 1-2GB | Medium |
| Mac Pro | Large | 8GB+ | Very Fast |

### Optimization Tips

1. **Use appropriate model size** for your hardware
2. **Close unnecessary apps** during transcription
3. **Use external microphone** for better accuracy
4. **Record in quiet environment**
5. **Keep app updated** for performance improvements

## 🔄 Updates

### Automatic Updates (Future)
- In-app update notifications
- Automatic download and installation
- Changelog display

### Manual Updates
```bash
# Update from source
git pull origin main
pip3 install -r requirements.txt --upgrade

# Rebuild if needed
./build_macos.sh
```

## 🏗 Building & Distribution

### Development Build
```bash
# Development mode
cd src
python3 main.py

# Debug mode
python3 main.py --debug
```

### Production Build
```bash
# Build app bundle
./build_macos.sh

# Create installer
./create_dmg.sh

# Sign for distribution (requires Apple Developer account)
codesign --force --deep --sign "Developer ID" dist/WisperFlow.app
```

### Code Signing & Notarization
```bash
# Sign the app
codesign --force --deep --sign "Developer ID Application: Your Name" dist/WisperFlow.app

# Create signed DMG
./create_dmg.sh

# Notarize (requires Apple Developer account)
xcrun notarytool submit WisperFlow-macOS.dmg --keychain-profile "notarytool-profile" --wait

# Staple notarization
xcrun stapler staple WisperFlow-macOS.dmg
```

## 📞 Support

### Getting Help
1. Check this README and troubleshooting section
2. Run compatibility test: `python3 test_macos_compatibility.py`
3. Check Console.app for error messages
4. Report issues with system information

### System Information
```bash
# Get system details for bug reports
sw_vers
python3 --version
system_profiler SPHardwareDataType
system_profiler SPAudioDataType
```

## 🤝 Contributing

Contributions for macOS-specific improvements are welcome:
- Performance optimizations
- Native macOS features
- UI/UX improvements
- Bug fixes

## 📄 License

Same license as the main WisperFlow Local project.

---

**Note**: This macOS version maintains full compatibility with the Windows version while adding macOS-specific enhancements and optimizations.