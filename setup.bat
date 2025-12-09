@echo off
echo ================================================
echo     RAG System - Windows Setup Script
echo ================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Python found!
echo.

REM Check Ollama
ollama --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Ollama is not installed
    echo Please install Ollama from https://ollama.com/download/windows
    echo After installing, run: ollama pull gemma3:4b
    echo.
) else (
    echo [2/5] Ollama found!
    echo.
)

REM Install Python dependencies
echo [3/5] Installing Python packages...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install packages
    pause
    exit /b 1
)
echo.

REM Create .env file if not exists
if not exist .env (
    echo [4/5] Creating .env file...
    copy .env.example .env >nul 2>&1
    echo Created .env file
) else (
    echo [4/5] .env file already exists
)
echo.

REM Check documents
if not exist documents\*.txt (
    echo [WARNING] No documents found in documents/ folder
    echo Please add .txt files to documents/ folder
    echo.
) else (
    echo [5/5] Documents found!
)

echo.
echo ================================================
echo     Setup Complete!
echo ================================================
echo.
echo Next steps:
echo 1. Make sure Ollama is running: ollama serve
echo 2. Pull the model: ollama pull gemma3:4b
echo 3. Run CLI: python main.py
echo 4. Run GUI: python main_gui.py
echo 5. Or use: run.bat
echo.
pause
