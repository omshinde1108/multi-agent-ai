"""
FastAPI Backend
---------------
Exposes REST endpoints for the multi-agent system.
Run with: uvicorn backend.api.main:app --reload --port 8000
"""

import time
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.crew import run_crew
from backend.memory.shared_memory import memory
from backend.agents.base_agent import call_ollama

# ---------------------------------------------------------------------------
# App init
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Multi-Agent AI System",
    description="Collaborative AI agents powered by Ollama (100% free & local)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.isdir(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------

class TaskRequest(BaseModel):
    task: str = Field(..., min_length=5, max_length=2000, description="The task to process")
    model: str = Field(default="llama3.2", description="Ollama model name to use")


class HealthResponse(BaseModel):
    status: str
    ollama_reachable: bool
    timestamp: float


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", include_in_schema=False)
async def serve_frontend():
    index_path = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Multi-Agent AI System API", "docs": "/docs"}


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    try:
        result = call_ollama("Say OK and nothing else.", model="llama3.2", timeout=10)
        ollama_ok = not result.startswith("[ERROR]")
    except Exception:
        ollama_ok = False
    return {
        "status": "running",
        "ollama_reachable": ollama_ok,
        "timestamp": time.time(),
    }


@app.post("/run-task", tags=["Agents"])
async def run_task(request: TaskRequest):
    if not request.task.strip():
        raise HTTPException(status_code=400, detail="Task cannot be empty.")
    result = run_crew(task=request.task.strip(), model=request.model)
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result)
    return result


@app.get("/sessions", tags=["Memory"])
async def list_sessions():
    return {"sessions": memory.list_sessions()}


@app.get("/sessions/{session_id}", tags=["Memory"])
async def get_session(session_id: str):
    session = memory.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found.")
    return session


@app.delete("/sessions/{session_id}", tags=["Memory"])
async def delete_session(session_id: str):
    file_path = memory.storage_path / f"{session_id}.json"
    if file_path.exists():
        os.remove(file_path)
    if session_id in memory.sessions:
        del memory.sessions[session_id]
    return {"deleted": True, "session_id": session_id}


@app.get("/models", tags=["System"])
async def list_models():
    import requests
    try:
        resp = requests.get("http://localhost:11434/api/tags", timeout=5)
        resp.raise_for_status()
        models = [m["name"] for m in resp.json().get("models", [])]
        return {"models": models}
    except Exception as e:
        return {"models": [], "error": str(e)}
