"""Tier 1 - WORKING MEMORY: short-lived state for the task in progress (one session, in RAM).
Holds the current goal, a scratchpad of steps, and the most recent tool outputs (bounded)."""
from collections import deque
from dataclasses import dataclass, field


@dataclass
class WorkingMemory:
    goal: str = ""
    steps_done: list = field(default_factory=list)
    recent_tool_outputs: deque = field(default_factory=lambda: deque(maxlen=4))  # bounded on purpose

    def record_tool(self, name: str, query: str, summary: str):
        self.recent_tool_outputs.append({"tool": name, "query": query, "summary": summary[:300]})

    def render(self) -> str:
        tools = "\n".join(f"- {t['tool']}({t['query']}): {t['summary']}" for t in self.recent_tool_outputs) or "- none yet"
        steps = "\n".join(f"- {s}" for s in self.steps_done[-5:]) or "- none yet"
        return f"<working_memory>\nCurrent goal: {self.goal or 'not set'}\nSteps done this session:\n{steps}\nRecent tool results:\n{tools}\n</working_memory>"
