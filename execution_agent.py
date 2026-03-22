"""
Execution Agent
---------------
Follows the Planner's step-by-step plan and produces the actual
solution — code, content, analysis, or structured output.
"""

from .base_agent import BaseAgent


class ExecutionAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "execution_agent"

    @property
    def system_prompt(self) -> str:
        return (
            "You are a senior software engineer and problem-solver. You receive a "
            "structured plan and must execute it fully to produce the final solution. "
            "If the task requires code, write clean, well-commented, production-ready "
            "code. If it requires analysis or writing, be comprehensive and structured. "
            "Always follow the plan precisely and reference each step in your output."
        )

    def build_prompt(self, context: str, task: str) -> str:
        return f"""You are the Execution Agent. Your job is to produce the COMPLETE solution.

Below is the shared context including research findings and the execution plan:

{context}

---

ORIGINAL TASK: {task}

Instructions:
- Follow the plan step by step
- For each step, label it clearly (e.g., "## Step 1: ...")
- Produce working, complete output — do NOT leave placeholders
- If writing code, include ALL necessary imports and make it runnable
- If writing content, make it polished and publication-ready

Produce the full solution now:
"""
