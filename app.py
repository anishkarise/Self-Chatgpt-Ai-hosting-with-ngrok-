"""
Self ChatGPT - FastAPI Backend with Ollama Integration
======================================================
A personal AI chatbot hosting solution using FastAPI, Ollama, and ngrok.
"""

import os
import json
import time
import sqlite3
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from pydantic import BaseModel
import httpx

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# ============================================
# Configuration from Environment Variables
# ============================================

NGROK_AUTH_TOKEN = os.getenv("NGROK_AUTH_TOKEN", "your_ngrok_token_here")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
API_PORT = int(os.getenv("API_PORT", "8080"))
CHAT_TITLE = os.getenv("CHAT_TITLE", "Self ChatGPT")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama3.2:7b")
MAX_CONTEXT_LENGTH = int(os.getenv("MAX_CONTEXT_LENGTH", "4096"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
ENABLE_HISTORY = os.getenv("ENABLE_HISTORY", "true").lower() == "true"
MAX_HISTORY_MESSAGES = int(os.getenv("MAX_HISTORY_MESSAGES", "50"))

# ============================================
# Database Setup for Chat History
# ============================================

DB_PATH = Path(__file__).parent / "chat_history.db"

def init_db():
    """Initialize SQLite database for chat history"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT UNIQUE NOT NULL,
            title TEXT DEFAULT "New Chat",
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ("user", "assistant")),
            content TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_messages_session 
        ON messages(session_id, timestamp)
    """)
    
    conn.commit()
    conn.close()

def get_or_create_session(session_id: str = None) -> str:
    """Get existing session or create a new one"""
    import uuid
    
    if not ENABLE_HISTORY:
        return "default"
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if session_id:
        cursor.execute("SELECT session_id FROM sessions WHERE session_id = ?", (session_id,))
        result = cursor.fetchone()
        
        if result:
            cursor.execute(
                "UPDATE sessions SET updated_at = CURRENT_TIMESTAMP WHERE session_id = ?",
                (session_id,)
            )
            conn.commit()
            conn.close()
            return session_id
    
    new_session_id = str(uuid.uuid4())[:8]
    cursor.execute(
        "INSERT INTO sessions (session_id, title) VALUES (?, ?)",
        (new_session_id, "New Chat")
    )
    conn.commit()
    conn.close()
    return new_session_id

def save_message(session_id: str, role: str, content: str):
    """Save a message to the database"""
    if not ENABLE_HISTORY:
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
        (session_id, role, content)
    )
    
    cursor.execute("""
        DELETE FROM messages 
        WHERE id NOT IN (
            SELECT id FROM messages 
            WHERE session_id = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
        ) AND session_id = ?
    """, (session_id, MAX_HISTORY_MESSAGES, session_id))
    
    conn.commit()
    conn.close()

def get_chat_history(session_id: str, limit: int = 20) -> List[Dict[str, Any]]:
    """Retrieve chat history for a session"""
    if not ENABLE_HISTORY or session_id == "default":
        return []
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT role, content, timestamp FROM messages WHERE session_id = ? ORDER BY timestamp ASC LIMIT ?",
        (session_id, limit)
    )
    
    messages = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return messages

def get_all_sessions() -> List[Dict[str, Any]]:
    """Get all chat sessions"""
    if not ENABLE_HISTORY:
        return []
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT s.session_id, s.title, s.created_at, s.updated_at, COUNT(m.id) as message_count
        FROM sessions s
        LEFT JOIN messages m ON s.session_id = m.session_id
        GROUP BY s.session_id
        ORDER BY s.updated_at DESC
    """)
    
    sessions = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return sessions

# ============================================
# Ollama Client
# ============================================

class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or OLLAMA_BASE_URL
    
    async def chat(self, model: str, messages: List[Dict[str, str]], temperature: float = None) -> str:
        """Send a chat request to Ollama"""
        temp = temperature if temperature is not None else TEMPERATURE
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": model,
                        "messages": messages,
                        "stream": False,
                        "options": {
                            "temperature": temp,
                            "num_ctx": MAX_CONTEXT_LENGTH
                        }
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data.get("message", {}).get("content", "Error: No response from model")
            except httpx.ConnectError:
                raise HTTPException(
                    status_code=503,
                    detail=f"Cannot connect to Ollama at {self.base_url}. Is Ollama running?"
                )
            except httpx.TimeoutException:
                raise HTTPException(
                    status_code=504,
                    detail="Request timed out. The model is taking too long to respond."
                )
    
    async def stream_chat(self, model: str, messages: List[Dict[str, str]], temperature: float = None):
        """Stream chat responses from Ollama"""
        temp = temperature if temperature is not None else TEMPERATURE
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/api/chat",
                    json={
                        "model": model,
                        "messages": messages,
                        "stream": True,
                        "options": {
                            "temperature": temp,
                            "num_ctx": MAX_CONTEXT_LENGTH
                        }
                    }
                ) as response:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str.strip() == "[DONE]":
                                break
                            try:
                                data = json.loads(data_str)
                                content = data.get("message", {}).get("content", "")
                                if content:
                                    yield f'data: {json.dumps({"token": content})}\n\n'
                            except json.JSONDecodeError:
                                continue
            except httpx.ConnectError:
                yield f'data: {json.dumps({"error": "Cannot connect to Ollama"})}\n\n'

    async def list_models(self) -> List[Dict[str, Any]]:
        """List available models in Ollama"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                data = response.json()
                return [{"name": m["name"], "size": m.get("size", 0)} for m in data.get("models", [])]
            except httpx.ConnectError:
                return []

    async def check_health(self) -> bool:
        """Check if Ollama is running"""
        async with httpx.AsyncClient(timeout=5.0) as client:
            try:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
            except Exception:
                return False

# ============================================
# Pydantic Models for API
# ============================================

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    model: Optional[str] = None
    temperature: Optional[float] = None

class StreamChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    model: Optional[str] = None
    temperature: Optional[float] = None

class SessionRequest(BaseModel):
    action: str  # "create", "load", "delete"
    session_id: Optional[str] = None
    title: Optional[str] = None

# ============================================
# Global Instances
# ============================================

ollama_client = OllamaClient()

# ============================================
# Lifespan (Startup/Shutdown Events)
# ============================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events"""
    print("=" * 60)
    print("🤖 Self ChatGPT - Starting Up...")
    print(f"   Ollama URL: {OLLAMA_BASE_URL}")
    print(f"   Default Model: {DEFAULT_MODEL}")
    print(f"   Port: {API_PORT}")
    print("=" * 60)
    
    init_db()
    print("✅ Database initialized")
    
    health = await ollama_client.check_health()
    if health:
        print("✅ Ollama is connected and healthy")
        models = await ollama_client.list_models()
        if models:
            print(f"   Available models: {', '.join([m['name'] for m in models])}")
        else:
            print("⚠️  No models found. Run: ollama pull llama3.2:7b")
    else:
        print("❌ Ollama is not running! Start it with: ollama serve")
    
    yield
    
    print("\n👋 Self ChatGPT - Shutting down...")

# ============================================
# FastAPI Application
# ============================================

app = FastAPI(
    title="Self ChatGPT",
    description="Personal AI Chatbot hosted locally with Ollama",
    version="1.0.0",
    lifespan=lifespan
)

# Mount static files
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")



# ============================================
# API Endpoints
# ============================================

@app.get("/")
async def serve_frontend():
    """Serve the main chat interface"""
    # First, read and modify the template
    html_path = Path(__file__).parent / "index.html"
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()
    
    html = html.replace("{{ title }}", CHAT_TITLE)
    html = html.replace("{{ default_model }}", DEFAULT_MODEL)
    html = html.replace("{{ ollama_url }}", OLLAMA_BASE_URL)
    
    # Write to a temp file and serve it
    output_path = Path(__file__).parent / "index_rendered.html"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    
    return FileResponse(str(output_path), media_type="text/html")

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Handle chat messages (non-streaming)"""
    session_id = get_or_create_session(request.session_id)
    
    history = get_chat_history(session_id, limit=20)
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": request.message})
    
    model = request.model or DEFAULT_MODEL
    
    response_text = await ollama_client.chat(
        model=model,
        messages=messages,
        temperature=request.temperature
    )
    
    save_message(session_id, "user", request.message)
    save_message(session_id, "assistant", response_text)
    
    return {
        "response": response_text,
        "model": model,
        "session_id": session_id,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/chat/stream")
async def chat_stream(request: StreamChatRequest):
    """Handle streaming chat messages"""
    session_id = get_or_create_session(request.session_id)
    
    history = get_chat_history(session_id, limit=20)
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": request.message})
    
    model = request.model or DEFAULT_MODEL
    
    async def event_generator():
        async for chunk in ollama_client.stream_chat(model, messages, request.temperature):
            yield chunk
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )

@app.get("/api/sessions")
async def list_sessions():
    """Get all chat sessions"""
    sessions = get_all_sessions()
    return {"sessions": sessions}

@app.post("/api/session")
async def manage_session(request: SessionRequest):
    """Create, load, or delete a session"""
    if request.action == "create":
        new_id = get_or_create_session()
        return {"session_id": new_id, "message": "New session created"}
    
    elif request.action == "load":
        if not request.session_id:
            raise HTTPException(status_code=400, detail="Session ID required")
        
        history = get_chat_history(request.session_id)
        return {"session_id": request.session_id, "messages": history}
    
    elif request.action == "delete":
        if not request.session_id:
            raise HTTPException(status_code=400, detail="Session ID required")
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM messages WHERE session_id = ?", (request.session_id,))
        cursor.execute("DELETE FROM sessions WHERE session_id = ?", (request.session_id,))
        conn.commit()
        conn.close()
        
        return {"message": f"Session {request.session_id} deleted"}
    
    else:
        raise HTTPException(status_code=400, detail="Invalid action. Use: create, load, delete")

@app.get("/api/history/{session_id}")
async def get_history(session_id: str):
    """Get chat history for a specific session"""
    messages = get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}

@app.get("/api/models")
async def list_available_models():
    """List available Ollama models"""
    models = await ollama_client.list_models()
    return {"models": models}

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    is_healthy = await ollama_client.check_health()
    
    if is_healthy:
        models = await ollama_client.list_models()
        return {
            "status": "healthy",
            "ollama_connected": True,
            "models_available": len(models),
            "default_model": DEFAULT_MODEL
        }
    else:
        return {
            "status": "unhealthy",
            "ollama_connected": False,
            "error": "Ollama is not running"
        }

@app.get("/api/chat/q/{question}")
async def quick_chat(question: str):
    """Quick chat endpoint for testing (curl compatible)"""
    session_id = get_or_create_session()
    
    messages = [{"role": "user", "content": question}]
    model = DEFAULT_MODEL
    
    response_text = await ollama_client.chat(model=model, messages=messages)
    
    save_message(session_id, "user", question)
    save_message(session_id, "assistant", response_text)
    
    return {
        "response": response_text,
        "model": model,
        "session_id": session_id
    }

# ============================================
# Run the Application
# ============================================

if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "=" * 60)
    print("🚀 Starting Self ChatGPT Server")
    print("=" * 60)
    print(f"   📡 Access at: http://localhost:{API_PORT}")
    print(f"   📖 API Docs:  http://localhost:{API_PORT}/docs")
    print(f"   🔧 Ollama:    {OLLAMA_BASE_URL}")
    print("=" * 60 + "\n")
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=API_PORT,
        reload=False,
        log_level="info"
    )
