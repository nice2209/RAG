@echo off
title RAG System
echo Starting RAG System GUI...
python main_gui.py
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to start GUI
    echo Falling back to CLI...
    python main.py
)
pause
