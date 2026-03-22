@echo off
:: ═══════════════════════════════════════════════════════════════
::  NEXUS AI — Windows Startup Script
::  Usage: scripts\start.bat
:: ═══════════════════════════════════════════════════════════════

echo.
echo  ╔══════════════════════════════════════════╗
echo  ║       NEXUS AI — Multi-Agent System      ║
echo  ╚══════════════════════════════════════════╝
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)
echo [OK] Python found.

:: Check/activate venv
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo [OK] Virtual environment activated.
)

:: Install dependencies
pip install -q -r requirements.txt
echo [OK] Dependencies installed.

:: Create memory store
if not exist memory_store mkdir memory_store

echo.
echo [*] Starting server on http://localhost:8000
echo [*] API docs:  http://localhost:8000/docs
echo [*] Press Ctrl+C to stop.
echo.

python -m uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir backend
pause
