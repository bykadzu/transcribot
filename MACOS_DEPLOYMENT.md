# macOS Deployment Guide for WisperFlow Local

This guide covers testing, building, and deploying WisperFlow Local on macOS.

## 🧪 Testing Phase

### 1. Compatibility Testing

Run the compatibility test to verify all components work on macOS:

```bash
# Make the test script executable
chmod +x test_macos_compatibility.py

# Run comprehensive compatibility test
python3 test_macos_compatibility.py
```

This will test:
- Platform detection
- Python version compatibility
- All required dependencies
- Audio device detection
- GUI framework initialization
- System tray functionality
- Global hotkey support
- File operations
- macOS-specific features
- Whisper model loading

### 2. Manual Testing Checklist

#### Basic Functionality
- [ ] Application launches without errors
- [ ] Main window displays correctly
- [ ] All navigation panels work (Record, History, Settings, etc.)
- [ ] Audio device detection works
- [ ] Recording starts and stops properly
- [ ] Transcription produces accurate results
- [ ] Export functions work (TXT, MD, JSON, DOCX, PDF, SRT, VTT)

#### macOS-Specific Features
- [ ] System tray icon appears in menu bar
- [ ] Tray menu functions work
- [ ] Global hotkeys work (after granting permissions)
- [ ] Drag and drop from Finder works
- [ ] File associations work
- [ ] Microphone permissions are requested properly
- [ ] App works on both Intel and Apple Silicon Macs

#### UI/UX Testing
- [ ] Retina display support (crisp text and icons)
- [ ] Dark mode follows system preference
- [ ] Window resizing works properly
- [ ] Keyboard shortcuts work
- [ ] Tooltips display correctly

### 3. Performance Testing

Test with different Whisper models:

```bash
# Test with base model (fastest)
# Test with small model (balanced)
# Test with medium model (better accuracy)
# Test with large model (best accuracy, requires more RAM)
```

Monitor performance:
- CPU usage during transcription
- Memory usage with different models
- Battery impact on MacBooks
- Audio latency and quality

## 🏗 Building Phase

### 1. Development Build

For development and testing:

```bash
# Run directly from source
./launch_wisperflow_macos.sh

# Or run with debugging
cd src
python3 main.py --debug
```

### 2. Production Build

Create a standalone macOS application:

```bash
# Make build script executable
chmod +x build_macos.sh

# Build the application bundle
./build_macos.sh
```

This creates:
- `dist/WisperFlow.app` - The macOS application bundle
- All dependencies bundled inside the app
- Proper macOS app structure with Info.plist

### 3. Create DMG Installer

```bash
# Install create-dmg tool
brew install create-dmg

# Make DMG script executable
chmod +x create_dmg.sh

# Create the DMG installer
./create_dmg.sh
```

This creates:
- `WisperFlow-macOS.dmg` - Installer disk image
- Drag-and-drop installation interface
- Proper background and icon layout

## 📦 Distribution Phase

### 1. Code Signing (Optional but Recommended)

For distribution outside the Mac App Store:

```bash
# Get your Developer ID (requires Apple Developer account)
security find-identity -v -p codesigning

# Sign the application
codesign --force --deep --sign "Developer ID Application: Your Name" dist/WisperFlow.app

# Verify the signature
codesign --verify --verbose dist/WisperFlow.app
spctl --assess --verbose dist/WisperFlow.app
```

### 2. Notarization (For Gatekeeper)

To avoid Gatekeeper warnings:

```bash
# Create a ZIP of the signed app
ditto -c -k --keepParent dist/WisperFlow.app WisperFlow.zip

# Submit for notarization (requires Apple Developer account)
xcrun notarytool submit WisperFlow.zip \
    --keychain-profile "notarytool-profile" \
    --wait

# Staple the notarization ticket
xcrun stapler staple dist/WisperFlow.app

# Create final DMG with notarized app
./create_dmg.sh
```

### 3. Distribution Checklist

Before releasing:

- [ ] App is signed with valid Developer ID
- [ ] App is notarized by Apple
- [ ] DMG installer works on clean macOS installation
- [ ] All features work without developer tools installed
- [ ] Microphone permissions are requested properly
- [ ] App works on both Intel and Apple Silicon Macs
- [ ] Documentation is complete and accurate
- [ ] Version numbers are updated in all files

## 🧪 Testing on Different macOS Versions

### Minimum Requirements Testing

Test on macOS 10.13 (High Sierra):
- Verify basic functionality
- Check for deprecated API usage
- Ensure all dependencies work

### Current Version Testing

Test on latest macOS:
- Verify new security features work
- Test with latest Python versions
- Check for any new permission requirements

### Apple Silicon Testing

Test on M1/M2 Macs:
- Verify native ARM64 performance
- Test Rosetta 2 compatibility if needed
- Check memory usage and battery life

## 🔧 Troubleshooting Build Issues

### Common Build Problems

**PyInstaller fails**:
```bash
# Update PyInstaller
pip3 install --upgrade pyinstaller

# Clear cache
rm -rf build dist __pycache__

# Try with verbose output
pyinstaller wisperflow_macos.spec --clean --log-level DEBUG
```

**Missing dependencies**:
```bash
# Install all requirements
pip3 install -r requirements.txt
pip3 install -r requirements-macos.txt

# Check for missing modules
python3 -c "import sys; print(sys.path)"
```

**Code signing issues**:
```bash
# Check certificates
security find-identity -v -p codesigning

# Reset keychain if needed
security delete-keychain login.keychain
security create-keychain login.keychain
```

### Performance Issues

**Large app bundle size**:
- Exclude unnecessary files in PyInstaller spec
- Use UPX compression (not recommended for macOS)
- Remove debug symbols

**Slow startup**:
- Optimize imports in main.py
- Lazy load heavy dependencies
- Profile startup time

## 📋 Deployment Automation

### Automated Build Script

Create `deploy_macos.sh`:

```bash
#!/bin/bash
set -e

echo "Starting macOS deployment build..."

# Clean previous builds
rm -rf build dist *.dmg

# Run tests
python3 test_macos_compatibility.py

# Build application
./build_macos.sh

# Sign if certificate available
if security find-identity -v -p codesigning | grep -q "Developer ID"; then
    echo "Signing application..."
    codesign --force --deep --sign "Developer ID Application" dist/WisperFlow.app
fi

# Create DMG
./create_dmg.sh

# Verify final product
echo "Verifying build..."
spctl --assess --verbose dist/WisperFlow.app || echo "Warning: App not notarized"

echo "Build complete: WisperFlow-macOS.dmg"
```

### CI/CD Integration

For GitHub Actions or similar:

```yaml
name: Build macOS
on: [push, pull_request]

jobs:
  build-macos:
    runs-on: macos-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install -r requirements-macos.txt
        brew install create-dmg
    
    - name: Run tests
      run: python3 test_macos_compatibility.py
    
    - name: Build application
      run: ./build_macos.sh
    
    - name: Create DMG
      run: ./create_dmg.sh
    
    - name: Upload artifacts
      uses: actions/upload-artifact@v3
      with:
        name: WisperFlow-macOS
        path: WisperFlow-macOS.dmg
```

## 📊 Quality Assurance

### Pre-Release Testing

1. **Clean Installation Test**:
   - Test on fresh macOS installation
   - Verify all dependencies are bundled
   - Check first-run experience

2. **Permission Testing**:
   - Test microphone permission flow
   - Test accessibility permission for hotkeys
   - Verify graceful handling of denied permissions

3. **Compatibility Testing**:
   - Test on Intel Macs
   - Test on Apple Silicon Macs
   - Test on different macOS versions

4. **Stress Testing**:
   - Long recording sessions
   - Large file imports
   - Multiple concurrent operations

### Release Criteria

Before releasing to users:

- [ ] All automated tests pass
- [ ] Manual testing checklist completed
- [ ] Performance benchmarks meet requirements
- [ ] Security review completed
- [ ] Documentation is accurate and complete
- [ ] Version numbers are consistent
- [ ] Release notes are prepared

## 🚀 Release Process

1. **Tag the release**:
   ```bash
   git tag -a v1.0.0-macos -m "macOS release v1.0.0"
   git push origin v1.0.0-macos
   ```

2. **Upload to distribution channels**:
   - GitHub Releases
   - Direct download links
   - Package managers (Homebrew, etc.)

3. **Update documentation**:
   - Installation guides
   - Compatibility information
   - Known issues

4. **Announce the release**:
   - Release notes
   - Social media
   - User notifications

This comprehensive deployment process ensures a high-quality macOS version of WisperFlow Local that provides a native, polished experience for Mac users.