# WisperFlow Local - Build Quick Start

## TL;DR - Build Everything

```cmd
build_all.bat
```

This creates:
- Standalone executable
- Windows installer
- Portable ZIP package

## Individual Steps

### 1. Build Executable Only
```cmd
build_executable.bat
```
Output: `dist\WisperFlow\WisperFlow.exe`

### 2. Create Installer (requires NSIS)
```cmd
build_installer.bat
```
Output: `WisperFlow_Setup.exe`

### 3. Create Portable Version
```cmd
create_portable.bat
```
Output: `WisperFlow_Portable.zip`

### 4. Test Executable
```cmd
test_executable.bat
```

## Prerequisites

- Python 3.8+ installed
- Internet connection (first time only)
- NSIS (optional, for installer)

## First Time Setup

1. Install Python from https://www.python.org/
2. Clone/download WisperFlow Local
3. Run `build_all.bat`
4. Wait 15-30 minutes
5. Done!

## Troubleshooting

**Build fails?**
- Make sure Python is in PATH
- Run `pip install -r requirements.txt`
- Try `build_executable.bat` alone first

**Installer fails?**
- Install NSIS from https://nsis.sourceforge.io/
- Add NSIS to PATH
- Or skip installer and use portable version

**Executable won't start?**
- Test on clean Windows 10/11
- Check antivirus isn't blocking
- Run from command line to see errors

## Distribution

**For most users**: Distribute `WisperFlow_Setup.exe`

**For portable use**: Distribute `WisperFlow_Portable.zip`

## File Sizes

Everything is ~1.5-2GB (includes PyTorch and Whisper)

## More Help

See `BUILD_GUIDE.md` for detailed instructions.
