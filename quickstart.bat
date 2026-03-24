@echo off
REM Text Agent - Windows Quick Start Script

echo ======================================
echo Text Agent - Quick Start
echo ======================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found! Please install Python 3.11+
    exit /b 1
)

REM Activate virtual environment if exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo Virtual environment not found. Run setup.bat first.
    exit /b 1
)

echo.
echo Select mode:
echo 1) CLI Agent
echo 2) API Server
echo 3) Scheduled Tasks
echo.
set /p choice="Enter choice [1-3]: "

if "%choice%"=="1" (
    python text_agent.py
) else if "%choice%"=="2" (
    echo Starting API server on http://localhost:5000
    python server_agent.py
) else if "%choice%"=="3" (
    python scheduled_agent.py
) else (
    echo Invalid choice
    exit /b 1
)
