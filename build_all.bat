@echo off
REM Complete build script for WisperFlow Local
REM Builds executable, creates installer, and packages portable version

echo ========================================
echo WisperFlow Local - Complete Build
echo ========================================
echo.
echo This script will:
echo 1. Build the standalone executable
echo 2. Create Windows installer (if NSIS available)
echo 3. Create portable ZIP package
echo.
echo This may take 15-30 minutes...
echo.
pause

REM Step 1: Build executable
echo.
echo ========================================
echo Step 1: Building Executable
echo ========================================
call build_executable.bat
if errorlevel 1 (
    echo ERROR: Executable build failed
    pause
    exit /b 1
)

REM Step 2: Create installer (if NSIS available)
echo.
echo ========================================
echo Step 2: Creating Installer
echo ========================================
where makensis >nul 2>&1
if errorlevel 1 (
    echo NSIS not found - skipping installer creation
    echo You can install NSIS from: https://nsis.sourceforge.io/
) else (
    call build_installer.bat
    if errorlevel 1 (
        echo WARNING: Installer creation failed
        echo Continuing with portable version...
    )
)

REM Step 3: Create portable version
echo.
echo ========================================
echo Step 3: Creating Portable Version
echo ========================================
call create_portable.bat
if errorlevel 1 (
    echo ERROR: Portable version creation failed
    pause
    exit /b 1
)

REM Summary
echo.
echo ========================================
echo Build Complete!
echo ========================================
echo.
echo Created files:
if exist "dist\WisperFlow\WisperFlow.exe" echo   [OK] Executable: dist\WisperFlow\WisperFlow.exe
if exist "WisperFlow_Setup.exe" echo   [OK] Installer: WisperFlow_Setup.exe
if exist "WisperFlow_Portable.zip" echo   [OK] Portable: WisperFlow_Portable.zip
echo.
echo Next steps:
echo 1. Test the executable: test_executable.bat
echo 2. Test on clean Windows installation
echo 3. Distribute to users
echo.
pause
