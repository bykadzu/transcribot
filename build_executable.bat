@echo off
REM Build script for WisperFlow Local standalone executable
REM This script creates a Windows executable using PyInstaller

echo ========================================
echo WisperFlow Local - Build Executable
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo [1/5] Checking PyInstaller installation...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
    if errorlevel 1 (
        echo ERROR: Failed to install PyInstaller
        pause
        exit /b 1
    )
)

echo [2/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [3/5] Cleaning previous build...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [4/5] Building executable with PyInstaller...
echo This may take several minutes...
pyinstaller wisperflow.spec --clean
if errorlevel 1 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo [5/5] Build complete!
echo.
echo ========================================
echo Executable location: dist\WisperFlow\WisperFlow.exe
echo ========================================
echo.
echo You can now:
echo 1. Test the executable by running: dist\WisperFlow\WisperFlow.exe
echo 2. Create an installer using build_installer.bat
echo.
pause
