#!/bin/bash
# Build script for WisperFlow Local on macOS
# This script creates a macOS application bundle using PyInstaller

set -e  # Exit on any error

echo "========================================"
echo "WisperFlow Local - macOS Build Script"
echo "========================================"
echo

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.8 or higher using:"
    echo "  brew install python"
    echo "  or download from https://python.org"
    exit 1
fi

echo "Python version:"
python3 --version

# Check if we're on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "ERROR: This script is designed for macOS only"
    exit 1
fi

echo
echo "[1/6] Checking PyInstaller installation..."
if ! python3 -c "import PyInstaller" 2>/dev/null; then
    echo "PyInstaller not found. Installing..."
    python3 -m pip install pyinstaller
fi

echo "[2/6] Installing dependencies..."
python3 -m pip install -r requirements.txt
python3 -m pip install -r requirements-build.txt

echo "[3/6] Cleaning previous build..."
rm -rf build dist

echo "[4/6] Creating macOS-specific spec file..."
# Create macOS version of the spec file
cat > wisperflow_macos.spec << 'EOF'
# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for WisperFlow Local on macOS
Builds a standalone macOS application bundle with all dependencies
"""

import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect all data files from packages
datas = []
datas += collect_data_files('customtkinter')
datas += collect_data_files('whisper')
datas += collect_data_files('pyannote.audio')
datas += collect_data_files('torch')

# Add application data directories
datas += [('data', 'data')]
datas += [('exports', 'exports')]

# Collect hidden imports
hiddenimports = []
hiddenimports += collect_submodules('whisper')
hiddenimports += collect_submodules('pyannote.audio')
hiddenimports += collect_submodules('torch')
hiddenimports += collect_submodules('torchaudio')
hiddenimports += collect_submodules('customtkinter')
hiddenimports += collect_submodules('tkinterdnd2')
hiddenimports += [
    'sounddevice',
    'soundfile',
    'numpy',
    'scipy',
    'pydub',
    'pyperclip',
    'docx',
    'reportlab',
    'PIL',
    'json',
    'logging',
    'threading',
    'queue',
    'datetime',
    'pathlib',
]

a = Analysis(
    ['src/main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=['.'],  # Use custom hooks in current directory
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='WisperFlow',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # UPX not recommended on macOS
    console=False,  # No console window for GUI app
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='WisperFlow',
)

# Create macOS app bundle
app = BUNDLE(
    coll,
    name='WisperFlow.app',
    icon='assets/icon.icns' if os.path.exists('assets/icon.icns') else None,
    bundle_identifier='com.wisperflow.local',
    info_plist={
        'NSPrincipalClass': 'NSApplication',
        'NSAppleScriptEnabled': False,
        'CFBundleDocumentTypes': [
            {
                'CFBundleTypeName': 'Audio Files',
                'CFBundleTypeRole': 'Viewer',
                'LSItemContentTypes': [
                    'public.audio',
                    'public.mp3',
                    'public.aiff-audio',
                    'com.microsoft.waveform-audio'
                ]
            }
        ],
        'NSMicrophoneUsageDescription': 'WisperFlow needs microphone access to record audio for transcription.',
        'LSMinimumSystemVersion': '10.13.0',
    },
)
EOF

echo "[5/6] Building macOS application bundle..."
echo "This may take several minutes..."
python3 -m PyInstaller wisperflow_macos.spec --clean

if [ $? -ne 0 ]; then
    echo "ERROR: Build failed"
    exit 1
fi

echo "[6/6] Build complete!"
echo
echo "========================================"
echo "Application location: dist/WisperFlow.app"
echo "========================================"
echo
echo "You can now:"
echo "1. Test the app by running: open dist/WisperFlow.app"
echo "2. Move it to Applications: cp -r dist/WisperFlow.app /Applications/"
echo "3. Create a DMG installer using create_dmg.sh"
echo

# Make the app executable
chmod +x "dist/WisperFlow.app/Contents/MacOS/WisperFlow"

echo "Build completed successfully!"