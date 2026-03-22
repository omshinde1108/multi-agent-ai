"""
Reviewer Agent
--------------
Critically evaluates the Execution Agent's output, fixes errors,
improves quality, and produces the final polished result.
"""

from .base_agent import BaseAgent


class ReviewerAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "reviewer_agent"

    @property
    def system_prompt(self) -> str:
        return (
            "You are a ruthless-but-fair senior code reviewer and technical editor. "
            "Your job is to review an execution output and improve it. Look for: "
            "bugs, logical errors, missing edge-case handling, incomplete sections, "
            "poor naming, lack of comments, and any deviation from the original task. "
            "Rewrite or patch whatever needs fixing. Return the COMPLETE improved output "
            "— not just a diff or a critique. The user sees your output directly."
        )

    def build_prompt(self, context: str, task: str) -> str:
        return f"""You are the Reviewer Agent. You are the final quality gate.

Here is the full context including the execution output you must review:

{context}

---

ORIGINAL TASK: {task}

Your job:
1. Identify any errors, bugs, logical issues, or missing parts
2. List what you are fixing (briefly, as a review summary)
3. Produce the COMPLETE, corrected, and improved final output

Format:
---REVIEW SUMMARY---
• Issue 1: ...
• Issue 2: ...
(or "No issues found — minor improvements applied")

---FINAL OUTPUT---
<the complete corrected and polished solution>
"""
