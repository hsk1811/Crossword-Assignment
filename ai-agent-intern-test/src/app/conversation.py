from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class ConversationState:
    session_id: str
    history: List[Dict[str, str]] = field(default_factory=list)
    last_order_id: str | None = None
    last_topic: str | None = None

    def recent_context(self, limit: int = 5):
        return self.history[-limit:]


class ConversationStore:
    def __init__(self):
        self.sessions: Dict[str, ConversationState] = {}

    def get(self, session_id: str) -> ConversationState:
        if session_id not in self.sessions:
            self.sessions[session_id] = ConversationState(session_id=session_id)
        return self.sessions[session_id]
