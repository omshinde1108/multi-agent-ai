"""
Base Agent
----------
All agents inherit from this class.
Handles Ollama communication, logging, and memory integration.
"""

import re
import time
from abc import ABC, abstractmethod
from typing import Optional

import requests

from backend.memory.shared_memory import SharedMemory


# ---------------------------------------------------------------------------
# Ollama helper
# ---------------------------------------------------------------------------

OLLAMA_URL = "http://localhost:11434/api/generate"


def call_ollama(
    prompt: str,
    model: str = "llama3.2",
    system: str = "",
    timeout: int = 300,
) -> str:
    """
    Send a prompt to the local Ollama instance and return the response text.
    Falls back gracefully if Ollama is unreachable.
    """
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
    }
    if system:
        payload["system"] = system

    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=timeout)
        resp.raise_for_status()
        return resp.json().get("response", "").strip()
    except requests.exceptions.ConnectionError:
        return (
            "[ERROR] Cannot connect to Ollama. "
            "Please ensure Ollama is running: `ollama serve`"
        )
    except requests.exceptions.Timeout:
        return "[ERROR] Ollama request timed out. Try a smaller model or shorter prompt."
    except Exception as e:
        return f"[ERROR] Ollama call failed: {e}"


# ---------------------------------------------------------------------------
# Base class
# ---------------------------------------------------------------------------


class BaseAgent(ABC):
    """
    Abstract base for all agents.

    Subclasses must implement:
        - system_prompt (property)  -> instructions given to the LLM
        - build_prompt(context)     -> full prompt string sent to LLM
        - name (property)           -> unique agent identifier string
    """

    def __init__(
        self,
        memory: SharedMemory,
        model: str = "llama3.2",
        verbose: bool = True,
    ):
        self.memory = memory
        self.model = model
        self.verbose = verbose

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique snake_case identifier e.g. 'research_agent'."""

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """System-level instructions that define the agent's persona and role."""

    @abstractmethod
    def build_prompt(self, context: str, task: str) -> str:
        """Construct the full user prompt given the shared context and original task."""

    def run(self, session_id: str, task: str) -> str:
        self._log(session_id, f"Starting - model={self.model}")
        context = self.memory.get_context_summary(session_id)
        prompt = self.build_prompt(context, task)
        self._log(session_id, "Waiting for LLM response...")
        start = time.time()
        output = call_ollama(prompt, model=self.model, system=self.system_prompt)
        elapsed = round(time.time() - start, 1)
        if output.startswith("[ERROR]"):
            self._log(session_id, output, level="error")
        else:
            self._log(session_id, f"Done in {elapsed}s ({len(output)} chars)")
            self.memory.store_agent_output(session_id, self.name, output)
        return output

    def _log(self, session_id: str, message: str, level: str = "info") -> None:
        if self.verbose:
            print(f"[{self.name.upper()}] {message}")
        self.memory.add_log(session_id, self.name, message, level=level)

    @staticmethod
    def clean(text: str) -> str:
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()
