@echo off
title Financial Ledger
cd /d "%~dp0"

echo Starting Financial Ledger (web app)...
echo Opening http://127.0.0.1:5001 in browser
echo.

set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" (
    echo.
    echo ERROR: Virtual environment not found at .venv
    echo Run: python -m venv .venv
    echo Then: .venv\Scripts\python.exe -m pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

"%PY%" --version 2>&1
"%PY%" run_app.py 2>&1
echo.
echo ---
echo The app stopped. Press any key to close this window.
pause >nul
