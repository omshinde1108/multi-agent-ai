"""
Crew Orchestrator
-----------------
Wires all four agents together into a sequential pipeline.
Each agent reads from and writes to shared memory, so every
downstream agent has full context from all prior agents.

Execution order:
  ResearchAgent → PlannerAgent → ExecutionAgent → ReviewerAgent
"""

import time
from typing import Dict, Any

from backend.agents import (
    ResearchAgent,
    PlannerAgent,
    ExecutionAgent,
    ReviewerAgent,
)
from backend.memory.shared_memory import memory


# ---------------------------------------------------------------------------
# Pipeline definition
# ---------------------------------------------------------------------------

AGENT_PIPELINE = [
    ResearchAgent,
    PlannerAgent,
    ExecutionAgent,
    ReviewerAgent,
]


def run_crew(task: str, model: str = "llama3") -> Dict[str, Any]:
    """
    Run the full multi-agent pipeline for a given task.

    Returns a structured dict with:
        session_id   — unique ID for this run
        task         — original task string
        agent_outputs— dict mapping agent name → output text
        final_result — the Reviewer's polished output
        logs         — list of log entries
        duration     — total wall-clock seconds
        status       — "success" | "error"
    """

    # 1. Create isolated memory session
    session_id = memory.create_session(task)
    memory.add_log(session_id, "crew", f"Pipeline started — model={model}")
    start_time = time.time()

    final_output = ""
    status = "success"

    try:
        # 2. Run agents sequentially
        for AgentClass in AGENT_PIPELINE:
            agent = AgentClass(memory=memory, model=model)
            memory.add_log(session_id, "crew", f"Handing off to {agent.name}")

            output = agent.run(session_id=session_id, task=task)

            # Stop pipeline early if LLM connection failed
            if output.startswith("[ERROR]"):
                memory.add_log(session_id, "crew", f"Pipeline halted: {output}", level="error")
                status = "error"
                final_output = output
                break

            final_output = output  # last successful output

        # 3. Prefer the reviewer's output as the final result
        reviewer_output = memory.get_agent_output(session_id, "reviewer_agent")
        if reviewer_output:
            final_output = reviewer_output

        memory.set_final_result(session_id, final_output)

    except Exception as exc:  # noqa: BLE001
        error_msg = f"[CREW ERROR] Unexpected failure: {exc}"
        memory.add_log(session_id, "crew", error_msg, level="error")
        status = "error"
        final_output = error_msg

    duration = round(time.time() - start_time, 2)
    memory.add_log(session_id, "crew", f"Pipeline finished in {duration}s — status={status}")
    memory.set_metadata(session_id, "duration", duration)
    memory.set_metadata(session_id, "status", status)
    memory.set_metadata(session_id, "model", model)

    # 4. Build response payload
    session = memory.get_session(session_id)
    return {
        "session_id": session_id,
        "task": task,
        "model": model,
        "agent_outputs": session["agent_outputs"],
        "final_result": final_output,
        "logs": session["logs"],
        "duration": duration,
        "status": status,
    }
