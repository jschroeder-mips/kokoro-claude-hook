@echo off
REM Kokoro TTS Hook for Claude Code - Windows Batch Wrapper
REM This script calls the PowerShell installer

echo.
echo ========================================
echo   Kokoro TTS Hook - Installation
echo ========================================
echo.

REM Check if PowerShell is available
where powershell >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: PowerShell not found. Please ensure PowerShell is installed.
    pause
    exit /b 1
)

REM Run the PowerShell script with elevated execution policy
powershell -ExecutionPolicy Bypass -File "%~dp0install.ps1"

REM Pause to show results
echo.
pause
