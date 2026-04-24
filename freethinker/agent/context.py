from dataclasses import dataclass, field
from typing import List


@dataclass
class AgentContext:
    cycle: int
    session_name: str
    session_path: str
    history_path: str
    local_summary_path: str
    global_summary_path: str
    recent_history: List[dict]      # [{cycle: int, content: str}, ...]
    local_summary: str
    global_summary: str
    local_summary_check_every: int
    context_window: int
