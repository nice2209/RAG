# 🦙 RAG System

**Retrieval-Augmented Generation** powered by **ChromaDB** + **Ollama** local LLM

A modern AI-powered document search and question-answering system that runs completely locally on your machine. No API keys required! (except optional HuggingFace)

## ✨ Features

- 🔍 **Smart Document Search** - Vector similarity search using ChromaDB
- 🦙 **Local AI** - Powered by Ollama (runs offline)
- 🎨 **Modern GUI** - Dark theme desktop application
- ⚡ **Fast Setup** - One-click installation scripts
- 📊 **Statistics Tracking** - Session stats and performance metrics
- 🌐 **Cross-platform** - Works on Windows, Linux, and macOS

## 📸 Screenshots

### CLI Interface
```
╔══════════════════════════════════════════════════════════════════╗
║   ██████╗  █████╗  ██████╗     ███████╗██╗   ██╗███████╗       ║
║   ██╔══██╗██╔══██╗██╔════╝     ██╔════╝╚██╗ ██╔╝██╔════╝       ║
║   ██████╔╝███████║██║  ███╗    ███████╗ ╚████╔╝ ███████╗       ║
║   ██╔══██╗██╔══██║██║   ██║    ╚════██║  ╚██╔╝  ╚════██║       ║
║   ██║  ██║██║  ██║╚██████╔╝    ███████║   ██║   ███████║       ║
║   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝     ╚══════╝   ╚═╝   ╚══════╝       ║
╚══════════════════════════════════════════════════════════════════╝
```

### GUI Application
Modern dark theme with chat-style interface

## 🚀 Quick Start

### Windows

1. **Download** this repository
2. **Run setup**:
   ```batch
   setup.bat
   ```
3. **Install Ollama** from [ollama.com](https://ollama.com/download/windows)
4. **Pull the model**:
   ```batch
   ollama pull gemma3:4b
   ```
5. **Run the app**:
   ```batch
   run.bat
   ```

### Linux / macOS

1. **Clone** the repository:
   ```bash
   git clone <your-repo-url>
   cd rag_basic
   ```

2. **Run setup**:
   ```bash
   chmod +x setup.sh run.sh
   ./setup.sh
   ```

3. **Install Ollama** from [ollama.com](https://ollama.com/download)

4. **Pull the model**:
   ```bash
   ollama pull gemma3:4b
   ```

5. **Run the app**:
   ```bash
   ./run.sh
   ```

## 📋 Prerequisites

- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **Ollama** - [Download](https://ollama.com/download)
- **8GB+ RAM** recommended for running local LLM

## 🛠️ Manual Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env

# Run CLI version
python main.py

# Run GUI version
python main_gui.py
```

## 📚 Adding Documents

Add your own `.txt` files to the `documents/` folder. The system will automatically:
1. Load all text files
2. Split them into chunks
3. Create vector embeddings
4. Store in ChromaDB for fast retrieval

Example:
```
documents/
├── ai_introduction.txt
├── machine_learning.txt
├── your_custom_doc.txt
└── ...
```

## 🎮 Usage

### Modes

**🔍 Search Mode**
- Searches documents using vector similarity
- Returns relevant document chunks
- No AI generation

**🦙 AI Mode (Ollama)**
- Uses retrieved documents as context
- Generates AI-powered answers
- Powered by local LLM

### Commands

| Command | Description |
|---------|-------------|
| `search` | Switch to search mode |
| `ollama` | Switch to AI mode |
| `stats` | Show session statistics |
| `help` | Display help |
| `quit` | Exit program |

## ⚙️ Configuration

### Changing the LLM Model

Edit `main.py`:
```python
OLLAMA_MODEL = "gemma3:4b"  # Change to your preferred model
```

Available models:
- `gemma3:4b` (recommended, ~3GB)
- `qwen2.5:1.5b` (fastest, ~1GB)
- `deepseek-r1:8b` (best quality, ~5GB)

Pull with:
```bash
ollama pull <model-name>
```

### Customizing Chunk Size

Edit `main.py`:
```python
def split_text(text, chunk_size=500, overlap=50):
```

## 📊 Performance

| Model | Size | Speed (CPU) | Quality |
|-------|------|-------------|---------|
| qwen2.5:1.5b | ~1GB | ~5s | Good |
| gemma3:4b | ~3GB | ~10s | Better |
| deepseek-r1:8b | ~5GB | ~30s | Best |

*First query is slower due to model loading

## 🏗️ Project Structure

```
rag_basic/
├── main.py              # CLI application
├── main_gui.py          # GUI application
├── setup.bat            # Windows setup script
├── setup.sh             # Linux/Mac setup script
├── run.bat              # Windows run script
├── run.sh               # Linux/Mac run script
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
├── documents/           # Your text documents
│   ├── ai_introduction.txt
│   ├── machine_learning.txt
│   └── ...
└── chroma_db_free/      # Vector database (auto-generated)
```

## 🐛 Troubleshooting

### "Ollama is not running"
```bash
# Start Ollama server
ollama serve
```

### GUI won't start
Make sure tkinter is installed:
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# macOS (included by default)
# Windows (included with Python)
```

### Slow AI responses
- Use a smaller model (qwen2.5:1.5b)
- Reduce context in prompts
- Ensure Ollama is using GPU if available

## 📝 License

MIT License - feel free to use and modify!

## 🤝 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## ⭐ Star This Project

If you found this helpful, please give it a star! ⭐

## 📧 Contact

Questions? Open an issue on GitHub!

---

Made with ❤️ using ChromaDB and Ollama
