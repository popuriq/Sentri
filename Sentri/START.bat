@echo off
title Sentri — AppSec Scanner
color 0A

echo.
echo  ================================================
echo   Sentri v1.0.0
echo   AI-Powered Application Security Scanner
echo  ================================================
echo.

:: ── Python check ─────────────────────────────────────────────────────────────
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python was not found on this machine.
    echo.
    echo  Install Python 3.8 or later from:
    echo    https://python.org/downloads
    echo.
    echo  Tick "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

:: ── Dependencies ─────────────────────────────────────────────────────────────
echo  Checking dependencies...
python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo  Installing required package: requests
    pip install -r requirements.txt --quiet
    if errorlevel 1 (
        echo  [ERROR] Could not install dependencies.
        echo  Try manually: pip install requests
        pause
        exit /b 1
    )
)
echo  Dependencies OK.
echo.

:: ── LLM runtime check ────────────────────────────────────────────────────────
curl -s http://localhost:11434 >nul 2>&1
if errorlevel 1 (
    echo  [WARNING] Local LLM runtime not detected on port 11434.
    echo.
    echo  Sentri needs a local LLM to review code.
    echo  See SETUP_LLM.md for setup instructions.
    echo.
    echo  Starting anyway — you can set up the LLM and retry.
    echo.
) else (
    echo  LLM runtime detected - ready.
    echo.
)

:: ── Optional: static analysis ─────────────────────────────────────────────────
semgrep --version >nul 2>&1
if errorlevel 1 (
    echo  [INFO] Static analysis tool not found.
    echo  The first-pass toggle will be unavailable.
    echo  To enable: pip install semgrep
    echo.
) else (
    echo  Static analysis tool found - ready.
    echo.
)

:: ── Launch ────────────────────────────────────────────────────────────────────
echo  Starting Sentri...
echo  Your browser will open automatically.
echo.
echo  Press Ctrl+C to stop.
echo  ================================================
echo.

cd /d "%~dp0"
python server.py

pause
