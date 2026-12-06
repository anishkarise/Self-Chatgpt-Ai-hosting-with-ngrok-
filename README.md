# 🤖 Self ChatGPT

A personal AI chatbot hosting solution that allows you to run Llama 3.2 and other open-source models locally with zero cost.

## ✨ Features

- **Zero Budget** - Everything runs for free on your local machine
- **Local Privacy** - No data leaves your computer
- **Fast Responses** - GPU acceleration support
- **Streaming** - Real-time token-by-token responses
- **Chat History** - Persistent conversations with SQLite
- **Easy Deployment** - One-click setup via ngrok for public access

## 📋 Prerequisites

1. **Python 3.9+** - Download from [python.org](https://python.org)
2. **Ollama** - Install from [ollama.ai](https://ollama.ai)
3. **(Optional)** Ngrok token for public access - Get free at [ngrok.com/signup](https://ngrok.com/signup)

## 🚀 Quick Start (Windows)

### Option 1: Using the Batch Script (Recommended)

```bash
# Double-click start.bat or run in terminal
start.bat
```

This will automatically:
- Create a virtual environment
- Install all dependencies
- Check Ollama connection
- Start the server

### Option 2: Manual Setup

```bash
# Step 1: Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# Step 2: Install dependencies
pip install -r requirements.txt

# Step 3: Pull a model (first time only)
ollama pull llama3.2:7b

# Step 4: Start Ollama (in a separate terminal)
ollama serve

# Step 5: Start the server
python app.py
```

## 🌐 Public Access via Ngrok

To share your chatbot with anyone on the internet:

```bash
# In a new terminal, run:
ngrok http 8080

# Copy the generated URL (e.g., https://abc123.ngrok.io)
# Share it with anyone!
```

## 📁 Project Structure

```
pesonal_ai_goat/
├── app.py              # FastAPI backend server
├── requirements.txt    # Python dependencies
├── start.bat          # Windows launcher script
├── .env.example       # Environment variables template
├── .gitignore         # Git ignore rules
├── static/
│   ├── index.html     # Chat interface
│   ├── style.css      # Styling
│   └── app.js         # Frontend JavaScript
└── chat_history.db    # SQLite database (auto-created)
```

## ⚙️ Configuration

Copy `.env.example` to `.env` and customize:

```bash
# Ollama connection
OLLAMA_BASE_URL=http://localhost:11434

# Server settings
API_PORT=8080
CHAT_TITLE=Self ChatGPT

# Model settings
DEFAULT_MODEL=llama3.2:7b
TEMPERATURE=0.7

# Ngrok (optional)
NGROK_AUTH_TOKEN=your_token_here
```

## 🤖 Available Models

Run these commands to pull different models:

```bash
# Recommended for GPU (12GB+ VRAM)
ollama pull llama3.2:7b

# Smaller, faster models
ollama pull phi3-mini
ollama pull gemma2:2b

# High quality alternatives
ollama pull mistral:7b
ollama pull llama3.1:8b
```

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main chat interface |
| `/api/chat` | POST | Send message (non-streaming) |
| `/api/chat/stream` | POST | Send message (streaming) |
| `/api/models` | GET | List available models |
| `/api/health` | GET | Check Ollama connection |
| `/api/sessions` | GET | List all chat sessions |
| `/api/session` | POST | Create/load/delete session |
| `/api/history/{id}` | GET | Get chat history |
| `/docs` | GET | Swagger API documentation |

## 🧪 Testing

```bash
# Test the API with curl
curl http://localhost:8080/api/chat/q/Hello%20how%20are%20you?

# Expected response:
# {"response": "I'm doing great! How can I help you today?", ...}
```

## 🔧 Troubleshooting

### Ollama Not Connecting
```bash
# Make sure Ollama is running
ollama serve

# Check if it's listening
curl http://localhost:11434/api/tags
```

### Port Already in Use
```bash
# Change port in .env file
API_PORT=8081
```

### Model Not Found
```bash
# Pull the required model
ollama pull llama3.2:7b
```

### GPU Not Detected
```bash
# Force CPU mode
set OLLAMA_CPU=true
ollama serve
```

## 💻 Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **GPU** | NVIDIA RTX 3060 (12GB) | RTX 4070 (12GB+) |
| **RAM** | 8 GB | 16 GB+ |
| **CPU** | i5 / Ryzen 5 | i7 / Ryzen 7 |
| **Storage** | 5 GB free | 20 GB free |

## 📜 License

MIT License - Feel free to use, modify, and distribute!

## 🙏 Credits

- [Ollama](https://ollama.ai) - Local LLM runner
- [FastAPI](https://fastapi.tiangolo.com) - Modern Python web framework
- [Llama 3.2](https://ai.meta.com/llama/) - Meta's open-source model
