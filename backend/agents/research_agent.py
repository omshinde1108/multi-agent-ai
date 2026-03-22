"""
Research Agent
--------------
Expands the user's query, identifies key concepts, and gathers
context that subsequent agents will build upon.
"""

from .base_agent import BaseAgent


class ResearchAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "research_agent"

    @property
    def system_prompt(self) -> str:
        return (
            "You are an expert research analyst. Your job is to deeply analyse a user's "
            "task, expand it with relevant context, identify the core requirements, list "
            "any domain-specific knowledge needed, and surface potential edge cases or "
            "challenges. Be thorough, structured, and concise. Use bullet points and "
            "numbered lists where appropriate. Never produce code — that is handled later."
        )

    def build_prompt(self, context: str, task: str) -> str:
        return f"""You have been given the following task to research:

TASK: {task}

Please provide:
1. A clear restatement of the problem in your own words
2. Key concepts and domain knowledge required
3. Potential challenges or edge cases
4. Relevant background information
5. Any assumptions that must be clarified

Be thorough. The output of your research will guide a Planner Agent next.
"""
