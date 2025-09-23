@echo off
echo 🚀 Mt5-Lab Professional ChatGPT Development Environment
echo ========================================================
cd /d "%~dp0"

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python first.
    pause
    exit /b 1
)

REM Install required packages (no OpenAI API needed)
echo 📦 Installing Python packages...
python -m pip install requests numpy pandas matplotlib --quiet

REM Launch ChatGPT integration
echo 🌐 Starting ChatGPT web integration system...
python chatgpt_integration.py

pause
