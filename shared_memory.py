"""
Shared Memory System
--------------------
Stores and manages context across all agents.
Supports in-memory storage with optional file persistence.
"""

import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional


class SharedMemory:
    """
    Central memory store shared across all agents in a task run.
    Each task gets its own isolated memory namespace.
    """

    def __init__(self, persist: bool = True, storage_dir: str = "memory_store"):
        self.sessions: Dict[str, Dict] = {}
        self.persist = persist
        self.storage_path = Path(storage_dir)
        if self.persist:
            self.storage_path.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Session management
    # ------------------------------------------------------------------

    def create_session(self, task: str) -> str:
        """Create a new memory session for a task run."""
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "id": session_id,
            "task": task,
            "created_at": time.time(),
            "agent_outputs": {},   # agent_name -> output text
            "logs": [],            # chronological log entries
            "metadata": {},        # arbitrary key-value store
            "final_result": None,
        }
        self._persist(session_id)
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict]:
        """Return full session data or load from disk."""
        if session_id not in self.sessions:
            self._load(session_id)
        return self.sessions.get(session_id)

    # ------------------------------------------------------------------
    # Writing helpers
    # ------------------------------------------------------------------

    def store_agent_output(self, session_id: str, agent_name: str, output: str) -> None:
        """Save an agent's output so downstream agents can read it."""
        session = self._require(session_id)
        session["agent_outputs"][agent_name] = output
        self.add_log(session_id, agent_name, f"Output stored ({len(output)} chars)")
        self._persist(session_id)

    def set_final_result(self, session_id: str, result: Any) -> None:
        session = self._require(session_id)
        session["final_result"] = result
        self._persist(session_id)

    def set_metadata(self, session_id: str, key: str, value: Any) -> None:
        session = self._require(session_id)
        session["metadata"][key] = value
        self._persist(session_id)

    def add_log(self, session_id: str, agent: str, message: str, level: str = "info") -> None:
        """Append a structured log entry."""
        session = self._require(session_id)
        session["logs"].append({
            "timestamp": time.time(),
            "agent": agent,
            "message": message,
            "level": level,
        })
        self._persist(session_id)

    # ------------------------------------------------------------------
    # Reading helpers
    # ------------------------------------------------------------------

    def get_agent_output(self, session_id: str, agent_name: str) -> Optional[str]:
        session = self._require(session_id)
        return session["agent_outputs"].get(agent_name)

    def get_all_outputs(self, session_id: str) -> Dict[str, str]:
        session = self._require(session_id)
        return dict(session["agent_outputs"])

    def get_logs(self, session_id: str) -> List[Dict]:
        session = self._require(session_id)
        return list(session["logs"])

    def get_context_summary(self, session_id: str) -> str:
        """Build a compact context string for agent prompts."""
        session = self._require(session_id)
        parts = [f"TASK: {session['task']}"]
        for agent, output in session["agent_outputs"].items():
            # Truncate very long outputs to keep prompt sizes reasonable
            snippet = output[:1500] + "..." if len(output) > 1500 else output
            parts.append(f"\n[{agent.upper()} OUTPUT]\n{snippet}")
        return "\n".join(parts)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _persist(self, session_id: str) -> None:
        if not self.persist:
            return
        file_path = self.storage_path / f"{session_id}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(self.sessions[session_id], f, indent=2)

    def _load(self, session_id: str) -> None:
        file_path = self.storage_path / f"{session_id}.json"
        if file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                self.sessions[session_id] = json.load(f)

    def _require(self, session_id: str) -> Dict:
        session = self.get_session(session_id)
        if session is None:
            raise ValueError(f"Session '{session_id}' not found.")
        return session

    # ------------------------------------------------------------------
    # History / listing
    # ------------------------------------------------------------------

    def list_sessions(self) -> List[Dict]:
        """Return lightweight summaries of all persisted sessions."""
        summaries = []
        if self.persist:
            for path in self.storage_path.glob("*.json"):
                try:
                    with open(path, "r") as f:
                        data = json.load(f)
                    summaries.append({
                        "id": data["id"],
                        "task": data["task"][:80],
                        "created_at": data["created_at"],
                        "agents_completed": list(data["agent_outputs"].keys()),
                    })
                except Exception:
                    pass
        return sorted(summaries, key=lambda x: x["created_at"], reverse=True)


# Module-level singleton so all backend modules share the same instance
memory = SharedMemory(persist=True)
