@echo off
title SaveIQ - AI Media Engine
echo ===================================================
echo   SAVE IQ - INTELLIGENT MEDIA DOWNLOADER
echo   (c) 2026 Syed Sajjad HussainWNLOADER
echo   (c) 2026 Syed Sajjad Hussain
echo ===================================================
echo.

:: Use the current directory as working directory
cd /d "%~dp0"

echo [INFO] Initializing SaveIQ Environment...

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b
)

:: Run the Python launcher script which handles everything
python launch.py

pause
