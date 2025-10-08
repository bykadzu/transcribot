@echo off
REM Create portable version of WisperFlow Local
REM Packages the executable folder into a distributable ZIP file

echo ========================================
echo WisperFlow Local - Create Portable
echo ========================================
echo.

REM Check if executable exists
if not exist "dist\WisperFlow\WisperFlow.exe" (
    echo ERROR: Executable not found!
    echo Please run build_executable.bat first
    pause
    exit /b 1
)

REM Check if 7-Zip or PowerShell is available for compression
where 7z >nul 2>&1
if errorlevel 1 (
    echo Using PowerShell for compression...
    powershell -Command "Compress-Archive -Path 'dist\WisperFlow\*' -DestinationPath 'WisperFlow_Portable.zip' -Force"
    if errorlevel 1 (
        echo ERROR: Failed to create ZIP file
        pause
        exit /b 1
    )
) else (
    echo Using 7-Zip for compression...
    7z a -tzip WisperFlow_Portable.zip .\dist\WisperFlow\*
    if errorlevel 1 (
        echo ERROR: Failed to create ZIP file
        pause
        exit /b 1
    )
)

echo.
echo ========================================
echo Portable version created: WisperFlow_Portable.zip
echo ========================================
echo.
echo Users can extract this ZIP and run WisperFlow.exe
echo No installation required!
echo.
pause
