@echo off
REM WisperFlow Local Launcher for Windows
REM This script launches the WisperFlow Local application

title WisperFlow Local

echo.
echo ========================================
echo    WisperFlow Local - Starting...
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from python.org
    echo.
    pause
    exit /b 1
)

REM Check if in correct directory
if not exist "src\main.py" (
    echo ERROR: Cannot find main.py
    echo Please run this script from the WisperFlow root directory
    echo.
    pause
    exit /b 1
)

REM Navigate to src directory and launch
echo Starting WisperFlow Local...
echo.
cd src
python main.py

REM If application exits with error, pause to show error message
if errorlevel 1 (
    echo.
    echo ========================================
    echo    Application exited with an error
    echo ========================================
    echo.
    pause
)
