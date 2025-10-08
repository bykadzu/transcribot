# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for WisperFlow Local
Builds a standalone Windows executable with all dependencies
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
    upx=True,
    console=False,  # No console window for GUI app
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico' if os.path.exists('assets/icon.ico') else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='WisperFlow',
)
