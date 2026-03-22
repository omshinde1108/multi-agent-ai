"""
Planner Agent
-------------
Reads the Research Agent's output and decomposes the task into
a clear, step-by-step execution plan.
"""

from .base_agent import BaseAgent


class PlannerAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "planner_agent"

    @property
    def system_prompt(self) -> str:
        return (
            "You are a senior technical project planner. You receive research findings "
            "and break them down into a precise, ordered execution plan. Each step must "
            "be actionable, specific, and self-contained. Think like an engineering "
            "lead: anticipate dependencies between steps, group related work, and ensure "
            "the plan is realistic. Do not write the solution itself — only the plan."
        )

    def build_prompt(self, context: str, task: str) -> str:
        return f"""You are the Planner Agent. Below is the shared context from the Research Agent.

{context}

---

ORIGINAL TASK: {task}

Based on the research above, produce a detailed step-by-step plan to solve this task.
Format your response as:

PLAN TITLE: <concise title>

OBJECTIVE: <one sentence goal>

STEPS:
Step 1: <title>
  - <detail>
  - <detail>

Step 2: <title>
  - <detail>
  ...

DEPENDENCIES: <any notes on ordering or prerequisites>

ESTIMATED COMPLEXITY: <Low / Medium / High> — <reason>

The Execution Agent will follow this plan exactly.
"""
