@echo off
REM Build installer for WisperFlow Local using NSIS
REM Requires NSIS to be installed: https://nsis.sourceforge.io/

echo ========================================
echo WisperFlow Local - Build Installer
echo ========================================
echo.

REM Check if executable exists
if not exist "dist\WisperFlow\WisperFlow.exe" (
    echo ERROR: Executable not found!
    echo Please run build_executable.bat first
    pause
    exit /b 1
)

REM Check if NSIS is installed
where makensis >nul 2>&1
if errorlevel 1 (
    echo ERROR: NSIS is not installed or not in PATH
    echo.
    echo Please install NSIS from: https://nsis.sourceforge.io/
    echo After installation, add NSIS to your PATH or run this script from NSIS directory
    pause
    exit /b 1
)

echo Building installer with NSIS...
makensis build_installer.nsi
if errorlevel 1 (
    echo ERROR: Installer build failed
    pause
    exit /b 1
)

echo.
echo ========================================
echo Installer created: WisperFlow_Setup.exe
echo ========================================
echo.
echo You can now distribute this installer to users
echo.
pause
