"""
Unit Tests — NEXUS AI
Tests memory system and agent imports without requiring Ollama.
Run with: pytest tests/ -v
"""

import sys
import os
import time
import pytest

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ── Memory System Tests ───────────────────────────────────────────────────

class TestSharedMemory:
    def setup_method(self):
        """Create a fresh in-memory store for each test."""
        from backend.memory.shared_memory import SharedMemory
        self.mem = SharedMemory(persist=False)

    def test_create_session(self):
        session_id = self.mem.create_session("Test task")
        assert session_id is not None
        session = self.mem.get_session(session_id)
        assert session["task"] == "Test task"

    def test_store_and_retrieve_output(self):
        sid = self.mem.create_session("task")
        self.mem.store_agent_output(sid, "research_agent", "research output here")
        result = self.mem.get_agent_output(sid, "research_agent")
        assert result == "research output here"

    def test_get_all_outputs(self):
        sid = self.mem.create_session("task")
        self.mem.store_agent_output(sid, "research_agent", "r")
        self.mem.store_agent_output(sid, "planner_agent", "p")
        all_out = self.mem.get_all_outputs(sid)
        assert set(all_out.keys()) == {"research_agent", "planner_agent"}

    def test_context_summary(self):
        sid = self.mem.create_session("Test task 123")
        self.mem.store_agent_output(sid, "research_agent", "Some research")
        ctx = self.mem.get_context_summary(sid)
        assert "Test task 123" in ctx
        assert "Some research" in ctx

    def test_add_log(self):
        sid = self.mem.create_session("task")
        self.mem.add_log(sid, "test_agent", "Test message", level="info")
        logs = self.mem.get_logs(sid)
        assert len(logs) >= 1
        last_log = logs[-1]
        assert last_log["agent"] == "test_agent"
        assert last_log["message"] == "Test message"
        assert last_log["level"] == "info"

    def test_set_final_result(self):
        sid = self.mem.create_session("task")
        self.mem.set_final_result(sid, "Final answer here")
        session = self.mem.get_session(sid)
        assert session["final_result"] == "Final answer here"

    def test_missing_session_returns_none(self):
        result = self.mem.get_session("nonexistent-id")
        assert result is None

    def test_require_raises_on_missing(self):
        with pytest.raises(ValueError):
            self.mem._require("bad-id")

    def test_metadata(self):
        sid = self.mem.create_session("task")
        self.mem.set_metadata(sid, "model", "llama3")
        session = self.mem.get_session(sid)
        assert session["metadata"]["model"] == "llama3"


# ── Agent Import Tests ────────────────────────────────────────────────────

class TestAgentImports:
    def test_import_all_agents(self):
        from backend.agents import (
            ResearchAgent, PlannerAgent,
            ExecutionAgent, ReviewerAgent
        )
        assert ResearchAgent is not None
        assert PlannerAgent is not None
        assert ExecutionAgent is not None
        assert ReviewerAgent is not None

    def test_agent_names(self):
        from backend.memory.shared_memory import SharedMemory
        from backend.agents import (
            ResearchAgent, PlannerAgent,
            ExecutionAgent, ReviewerAgent
        )
        mem = SharedMemory(persist=False)
        assert ResearchAgent(mem).name == "research_agent"
        assert PlannerAgent(mem).name == "planner_agent"
        assert ExecutionAgent(mem).name == "execution_agent"
        assert ReviewerAgent(mem).name == "reviewer_agent"

    def test_agent_system_prompts_not_empty(self):
        from backend.memory.shared_memory import SharedMemory
        from backend.agents import (
            ResearchAgent, PlannerAgent,
            ExecutionAgent, ReviewerAgent
        )
        mem = SharedMemory(persist=False)
        for AgentClass in [ResearchAgent, PlannerAgent, ExecutionAgent, ReviewerAgent]:
            agent = AgentClass(mem)
            assert len(agent.system_prompt) > 20, f"{agent.name} system_prompt is too short"

    def test_agent_build_prompt(self):
        from backend.memory.shared_memory import SharedMemory
        from backend.agents import ResearchAgent
        mem = SharedMemory(persist=False)
        agent = ResearchAgent(mem)
        prompt = agent.build_prompt("Some context", "Some task")
        assert "Some task" in prompt
        assert len(prompt) > 50


# ── FastAPI Endpoint Tests ────────────────────────────────────────────────

class TestAPIEndpoints:
    def setup_method(self):
        from fastapi.testclient import TestClient
        from backend.api.main import app
        self.client = TestClient(app)

    def test_root_responds(self):
        # Root might serve HTML or JSON — just check it doesn't 500
        resp = self.client.get("/")
        assert resp.status_code in (200, 307, 404)

    def test_sessions_endpoint(self):
        resp = self.client.get("/sessions")
        assert resp.status_code == 200
        data = resp.json()
        assert "sessions" in data

    def test_session_not_found(self):
        resp = self.client.get("/sessions/nonexistent-id-xyz")
        assert resp.status_code == 404

    def test_run_task_empty_fails(self):
        resp = self.client.post("/run-task", json={"task": "", "model": "llama3"})
        assert resp.status_code == 422  # Pydantic validation error (min_length=5)

    def test_run_task_too_short_fails(self):
        resp = self.client.post("/run-task", json={"task": "hi", "model": "llama3"})
        assert resp.status_code == 422


# ── Crew Import Test ──────────────────────────────────────────────────────

def test_crew_importable():
    from backend.crew import run_crew, AGENT_PIPELINE
    assert callable(run_crew)
    assert len(AGENT_PIPELINE) == 4
