@echo off
chcp 65001 >nul
title Self ChatGPT - AI Assistant
cls

echo ========================================
echo   ^🤖^  Self ChatGPT Setup & Run
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.9+ from https://python.org
    pause
    exit /b 1
)

echo [1/4] Python found: 
python --version
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo [2/4] Creating virtual environment...
    python -m venv venv
    echo     ^✅ Virtual environment created
) else (
    echo [2/4] Virtual environment already exists
)
echo.

REM Activate virtual environment
echo [3/4] Installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet
echo     ^✅ Dependencies installed
echo.

REM Check if Ollama is running
echo [4/4] Checking Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo     ^⚠️  Ollama is NOT running!
    echo     Please start Ollama first: ollama serve
    echo.
    echo     Or pull a model first: ollama pull llama3.2:7b
) else (
    echo     ^✅ Ollama is running and connected
)
echo.

echo ========================================
echo   Starting Self ChatGPT Server...
echo ========================================
echo.
echo   ^📡 Access at: http://localhost:8080
echo   ^📖 API Docs:  http://localhost:8080/docs
echo   Press Ctrl+C to stop the server
echo.

REM Start the FastAPI server
python app.py

pause
