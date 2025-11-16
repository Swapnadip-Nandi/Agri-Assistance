@echo off
REM AgriAssist Quick Launch Script for Windows
REM Double-click this file to run AgriAssist examples

echo.
echo ========================================
echo   AgriAssist - Agricultural AI System
echo ========================================
echo.

cd /d "%~dp0"

if not exist ".agri-venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run setup first.
    pause
    exit /b 1
)

echo Activating virtual environment...
call .agri-venv\Scripts\activate.bat

echo.
echo Running AgriAssist Examples...
echo.

python examples.py

echo.
echo ========================================
echo.
echo Run other commands:
echo   python test_agents.py         - Test all agents
echo   python view_logs.py --summary - View logs
echo   python demo_orchestrator.py   - Multi-agent demo
echo.
echo ========================================
echo.

pause
