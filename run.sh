#!/bin/bash

echo "Starting RAG System GUI..."
python3 main_gui.py

if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] Failed to start GUI"
    echo "Falling back to CLI..."
    python3 main.py
fi
