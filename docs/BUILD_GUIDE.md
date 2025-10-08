# WisperFlow Local - Build Guide

This guide explains how to create a standalone executable and installer for WisperFlow Local.

## Prerequisites

### Required Software

1. **Python 3.8 or higher**
   - Download from: https://www.python.org/downloads/
   - Make sure to add Python to PATH during installation

2. **PyInstaller** (installed automatically by build script)
   - Used to create standalone executable
   - Bundles Python runtime and all dependencies

3. **NSIS (Nullsoft Scriptable Install System)** - Optional, for installer
   - Download from: https://nsis.sourceforge.io/
   - Only needed if you want to create a Windows installer
   - Add NSIS to PATH after installation

### System Requirements

- Windows 10 or higher (64-bit)
- At least 4GB RAM
- 5GB free disk space for build process
- Internet connection (for downloading dependencies)

## Build Process

### Step 1: Build Standalone Executable

Run the build script:

```cmd
build_executable.bat
```

This script will:
1. Check Python installation
2. Install PyInstaller if needed
3. Install all dependencies from requirements.txt
4. Clean previous builds
5. Build the executable using PyInstaller

**Build time**: 5-15 minutes depending on your system

**Output**: `dist\WisperFlow\WisperFlow.exe` and all dependencies

### Step 2: Test the Executable

Before creating an installer, test the executable:

```cmd
test_executable.bat
```

Or manually run:

```cmd
dist\WisperFlow\WisperFlow.exe
```

**Test checklist**:
- [ ] Application starts without errors
- [ ] Audio recording works
- [ ] File import works
- [ ] Transcription works (test with small audio file)
- [ ] History saves and loads
- [ ] Dictionary features work
- [ ] Export functions work
- [ ] Settings persist
- [ ] Theme changes work
- [ ] Help system displays

### Step 3: Create Windows Installer (Optional)

If you want to create a professional installer:

```cmd
build_installer.bat
```

This creates `WisperFlow_Setup.exe` - a full Windows installer with:
- Start Menu shortcuts
- Desktop shortcut
- Proper uninstaller
- Registry entries
- Add/Remove Programs integration

## Build Configuration

### PyInstaller Spec File

The `wisperflow.spec` file controls the build process:

- **Entry point**: `src/main.py`
- **Console**: Disabled (GUI app)
- **Icon**: `assets/icon.ico` (if available)
- **Data files**: Includes `data/` and `exports/` directories
- **Hidden imports**: All required packages

### Customization

To customize the build:

1. **Change app icon**: Replace `assets/icon.ico`
2. **Modify version**: Edit `build_installer.nsi` (APP_VERSION)
3. **Add data files**: Edit `wisperflow.spec` (datas section)
4. **Exclude modules**: Edit `wisperflow.spec` (excludes section)

## Troubleshooting

### Build Fails

**Problem**: PyInstaller fails with import errors

**Solution**:
1. Make sure all dependencies are installed: `pip install -r requirements.txt`
2. Check for missing hidden imports in `wisperflow.spec`
3. Try rebuilding with `--clean` flag

**Problem**: Missing DLL errors

**Solution**:
1. Install Visual C++ Redistributable
2. Check if all binary dependencies are included
3. Add missing binaries to `wisperflow.spec`

### Executable Doesn't Start

**Problem**: Executable crashes on startup

**Solution**:
1. Run from command line to see error messages: `dist\WisperFlow\WisperFlow.exe`
2. Check if all data files are included
3. Verify Python version compatibility
4. Test on clean Windows installation

**Problem**: "Failed to execute script" error

**Solution**:
1. Rebuild with console enabled (for debugging): Edit `wisperflow.spec`, set `console=True`
2. Check for missing dependencies
3. Verify file paths are relative, not absolute

### Large Executable Size

**Problem**: Executable is very large (>1GB)

**Solution**:
- This is normal for Whisper-based applications
- PyTorch and Whisper models are large
- Consider using UPX compression (already enabled)
- Cannot reduce size significantly without removing features

### Installer Issues

**Problem**: NSIS not found

**Solution**:
1. Install NSIS from https://nsis.sourceforge.io/
2. Add NSIS to PATH: `C:\Program Files (x86)\NSIS`
3. Restart command prompt

**Problem**: Installer doesn't include all files

**Solution**:
1. Make sure executable is built first
2. Check `dist\WisperFlow\` directory exists
3. Verify NSIS script paths in `build_installer.nsi`

## Distribution

### What to Distribute

**Option 1: Portable Version**
- Zip the entire `dist\WisperFlow\` folder
- Users extract and run `WisperFlow.exe`
- No installation required
- Portable - can run from USB drive

**Option 2: Installer**
- Distribute `WisperFlow_Setup.exe`
- Professional installation experience
- Automatic shortcuts and uninstaller
- Recommended for most users

### File Size

- Executable folder: ~1.5-2GB (includes PyTorch, Whisper models)
- Installer: ~1.5-2GB (compressed)
- First run downloads Whisper models (~150MB-1.5GB depending on model)

### System Requirements for Users

Minimum:
- Windows 10 (64-bit)
- 4GB RAM
- 3GB free disk space
- Microphone (for recording)

Recommended:
- Windows 10/11 (64-bit)
- 8GB RAM
- 5GB free disk space
- NVIDIA GPU with CUDA support (for faster transcription)

## Testing on Clean System

Before distributing, test on a clean Windows installation:

1. **Use a VM or clean PC**
   - Windows 10/11 fresh install
   - No Python installed
   - No development tools

2. **Install and test**
   - Run installer or extract portable version
   - Launch application
   - Test all major features
   - Check for missing dependencies

3. **Common issues to check**
   - Visual C++ Redistributable (usually included)
   - Missing system DLLs
   - Antivirus false positives
   - Firewall blocking (if applicable)

## Continuous Integration

For automated builds, you can integrate with CI/CD:

```yaml
# Example GitHub Actions workflow
name: Build Executable

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: pip install pyinstaller
      - run: pyinstaller wisperflow.spec --clean
      - uses: actions/upload-artifact@v2
        with:
          name: WisperFlow-Windows
          path: dist/WisperFlow/
```

## Version Management

Update version numbers in:
1. `build_installer.nsi` - APP_VERSION
2. `src/main.py` - Application title/about dialog
3. README.md - Version information

## Support

For build issues:
1. Check this guide first
2. Review PyInstaller documentation: https://pyinstaller.org/
3. Check NSIS documentation: https://nsis.sourceforge.io/Docs/

## Next Steps

After successful build:
1. Test thoroughly on multiple systems
2. Create release notes
3. Update documentation
4. Distribute to users
5. Gather feedback
6. Plan updates

---

**Note**: The first build will take longer as PyInstaller analyzes dependencies. Subsequent builds are faster.
