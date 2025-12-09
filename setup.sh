#!/bin/bash

echo "================================================"
echo "    RAG System - Linux/Mac Setup Script"
echo "================================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo "Please install Python 3.8+ first"
    exit 1
fi

echo "[1/5] Python found: $(python3 --version)"
echo ""

# Check Ollama
if ! command -v ollama &> /dev/null; then
    echo "[WARNING] Ollama is not installed"
    echo "Install from: https://ollama.com/download"
    echo "After installing, run: ollama pull gemma3:4b"
    echo ""
else
    echo "[2/5] Ollama found: $(ollama --version)"
    echo ""
fi

# Install Python dependencies
echo "[3/5] Installing Python packages..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install packages"
    exit 1
fi
echo ""

# Create .env file if not exists
if [ ! -f .env ]; then
    echo "[4/5] Creating .env file..."
    cp .env.example .env 2>/dev/null || echo "HF_API_KEY=" > .env
    echo "Created .env file"
else
    echo "[4/5] .env file already exists"
fi
echo ""

# Check documents
if ls documents/*.txt 1> /dev/null 2>&1; then
    echo "[5/5] Documents found!"
else
    echo "[WARNING] No documents found in documents/ folder"
    echo "Please add .txt files to documents/ folder"
fi

echo ""
echo "================================================"
echo "     Setup Complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Make sure Ollama is running: ollama serve"
echo "2. Pull the model: ollama pull gemma3:4b"
echo "3. Run CLI: python3 main.py"
echo "4. Run GUI: python3 main_gui.py"
echo "5. Or use: ./run.sh"
echo ""
