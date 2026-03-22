# ⬡ NEXUS AI — Collaborative Multi-Agent System

> **100% Free · 100% Local · Zero API Keys · Open Source**
>
> A production-grade multi-agent AI system powered by Ollama and FastAPI.
> Four specialized agents — Research, Plan, Execute, Review — collaborate with shared memory to solve any task.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green?style=flat-square)
![Ollama](https://img.shields.io/badge/Ollama-local-orange?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-purple?style=flat-square)

---

## 📸 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER (Browser / CLI)                        │
└──────────────────────────┬──────────────────────────────────────┘
                           │  POST /run-task
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   FastAPI Backend (port 8000)                   │
│                    backend/api/main.py                          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Crew Orchestrator                            │
│                    backend/crew.py                              │
│                                                                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌──────────────┐│
│  │  Research   │───▶│   Planner   │───▶│  Execution  │───▶│   Reviewer   ││
│  │   Agent     │    │    Agent    │    │    Agent    │    │    Agent     ││
│  └─────────────┘    └─────────────┘    └─────────────┘    └──────────────┘│
│         │                 │                  │                   │         │
│         └─────────────────┴──────────────────┴───────────────────┘         │
│                                    │                                        │
│                          ┌─────────▼──────────┐                            │
│                          │   Shared Memory     │                            │
│                          │  (session store)    │                            │
│                          └─────────────────────┘                            │
└─────────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Ollama (Local LLM Server)                      │
│              llama3 / mistral / codellama / phi3                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🤖 The Four Agents

| Agent | Role | Input | Output |
|-------|------|-------|--------|
| **Research Agent** | Expands the task, identifies domain knowledge, edge cases | Raw task | Structured research notes |
| **Planner Agent** | Decomposes the task into numbered execution steps | Research notes + task | Step-by-step plan |
| **Execution Agent** | Implements the plan — code, content, analysis | Plan + research + task | Complete solution draft |
| **Reviewer Agent** | Audits the output, fixes bugs, improves quality | All prior outputs + task | Polished final result |

---

## 📁 Project Structure

```
multi-agent-ai/
├── backend/
│   ├── __init__.py
│   ├── crew.py                   ← Pipeline orchestrator
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py         ← Base class + Ollama client
│   │   ├── research_agent.py
│   │   ├── planner_agent.py
│   │   ├── execution_agent.py
│   │   └── reviewer_agent.py
│   ├── memory/
│   │   ├── __init__.py
│   │   └── shared_memory.py      ← Session-based memory system
│   └── api/
│       ├── __init__.py
│       └── main.py               ← FastAPI routes
├── frontend/
│   ├── index.html                ← Main UI
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── scripts/
│   ├── setup.sh                  ← First-time setup (Linux/Mac)
│   ├── start.sh                  ← Start server (Linux/Mac)
│   ├── start.bat                 ← Start server (Windows)
│   └── test_cli.py               ← CLI runner for testing
├── memory_store/                 ← Auto-created; stores session JSON files
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## ⚡ Quick Start (5 Minutes)

### Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| Python | 3.10+ | https://python.org |
| Git | any | https://git-scm.com |
| Ollama | latest | https://ollama.com |

---

### Step 1 — Install Ollama

**Linux / Mac:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**  
Download from https://ollama.com/download and run the installer.

---

### Step 2 — Pull a Model

```bash
ollama pull llama3       # Recommended (~4GB)
# OR
ollama pull mistral      # Faster, smaller (~4GB)
# OR
ollama pull phi3         # Very fast, lightweight (~2GB)
```

---

### Step 3 — Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/multi-agent-ai.git
cd multi-agent-ai
```

---

### Step 4 — Run Setup (First Time Only)

**Linux / Mac:**
```bash
bash scripts/setup.sh
```

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
mkdir memory_store
```

---

### Step 5 — Start the System

**Linux / Mac:**
```bash
source venv/bin/activate
bash scripts/start.sh
```

**Windows:**
```cmd
venv\Scripts\activate
scripts\start.bat
```

**Or directly:**
```bash
uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload
```

---

### Step 6 — Open the Web Interface

Open your browser and navigate to:

```
http://localhost:8000
```

The API documentation (Swagger UI) is available at:

```
http://localhost:8000/docs
```

---

## 🌐 API Reference

### `POST /run-task`

Run the full agent pipeline.

**Request:**
```json
{
  "task": "Write a Python web scraper for Hacker News",
  "model": "llama3"
}
```

**Response:**
```json
{
  "session_id": "uuid-here",
  "task": "Write a Python web scraper for Hacker News",
  "model": "llama3",
  "agent_outputs": {
    "research_agent": "...",
    "planner_agent": "...",
    "execution_agent": "...",
    "reviewer_agent": "..."
  },
  "final_result": "...polished output...",
  "logs": [...],
  "duration": 42.3,
  "status": "success"
}
```

### Other Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Liveness check + Ollama status |
| `GET` | `/models` | List available Ollama models |
| `GET` | `/sessions` | List all past task sessions |
| `GET` | `/sessions/{id}` | Get a specific session |
| `DELETE` | `/sessions/{id}` | Delete a session |

---

## 🧪 CLI Testing

Test without the web server:

```bash
# Activate venv first
source venv/bin/activate

# Run a task
python scripts/test_cli.py "Write a Python function to reverse a linked list"

# Use a different model
python scripts/test_cli.py "Explain Docker in simple terms" --model mistral

# Output raw JSON
python scripts/test_cli.py "Design a REST API for a blog" --json
```

---

## 🧠 Memory System

Each task run creates an isolated **session** with:

- **agent_outputs** — outputs from each agent stored by name
- **logs** — chronological timestamped log entries
- **metadata** — model used, duration, status
- **final_result** — the reviewer's polished output

Sessions are persisted to `memory_store/<session_id>.json` so you can reload past runs from the History panel in the UI.

---

## 🚀 Free Deployment Guide

### Frontend (GitHub Pages)

The frontend is a static HTML/CSS/JS app. You can host it for free on GitHub Pages.

1. Push your code to GitHub
2. Go to **Settings → Pages**
3. Set source to the `frontend/` folder (or root)
4. Your frontend will be live at `https://your-username.github.io/multi-agent-ai/`

> ⚠️ **Note:** GitHub Pages only serves static files. The FastAPI backend must run on your local machine or a cloud VM. Update `API_BASE` in `frontend/js/app.js` to point to your backend URL.

### Backend Options (Free Tiers)

| Platform | Free Tier | Notes |
|----------|-----------|-------|
| **Railway** | $5/month credit (free signup) | Easy FastAPI deploy, no Ollama support |
| **Render** | Free tier available | Spins down when idle |
| **Fly.io** | Generous free allowance | Docker-based, supports persistent storage |
| **Google Cloud Run** | 2M requests/month free | Cold starts, no Ollama |
| **Your own machine** | ✅ Always free | Best for Ollama (GPU optional) |

> 💡 **Best free setup:** Run Ollama + FastAPI locally, deploy the frontend to GitHub Pages. Use ngrok (`ngrok http 8000`) to expose your local backend to the internet temporarily.

---

## ➕ Adding a New Agent

1. Create `backend/agents/my_agent.py`:

```python
from .base_agent import BaseAgent

class MyAgent(BaseAgent):
    @property
    def name(self):
        return "my_agent"

    @property
    def system_prompt(self):
        return "You are a specialist in..."

    def build_prompt(self, context, task):
        return f"Context:\n{context}\n\nTask: {task}\n\nYour job: ..."
```

2. Add it to `backend/agents/__init__.py`
3. Add it to `AGENT_PIPELINE` in `backend/crew.py`
4. Add a pipeline step in `frontend/index.html`

---

## 🔧 Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server URL |
| `DEFAULT_MODEL` | `llama3` | Model used if none specified |
| `PORT` | `8000` | FastAPI server port |
| `MEMORY_DIR` | `memory_store` | Session persistence directory |

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "Add my feature"`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

---

*Built with ❤️ using Python, FastAPI, Ollama, and vanilla HTML/CSS/JS. Zero cost. Zero cloud dependencies. Full control.*
