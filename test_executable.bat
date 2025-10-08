@echo off
REM Test script for WisperFlow Local executable
REM Runs the built executable on a clean test environment

echo ========================================
echo WisperFlow Local - Test Executable
echo ========================================
echo.

REM Check if executable exists
if not exist "dist\WisperFlow\WisperFlow.exe" (
    echo ERROR: Executable not found!
    echo Please run build_executable.bat first
    pause
    exit /b 1
)

echo Testing executable...
echo.
echo Starting WisperFlow Local...
echo If the application starts successfully, test the following:
echo.
echo 1. Recording audio
echo 2. Importing audio files
echo 3. Transcription with different models
echo 4. History management
echo 5. Dictionary features
echo 6. Export functionality
echo 7. Settings and themes
echo 8. Help system
echo.
echo Press any key to launch the application...
pause >nul

cd dist\WisperFlow
start WisperFlow.exe
cd ..\..

echo.
echo Application launched. Check for any errors or issues.
echo.
pause
