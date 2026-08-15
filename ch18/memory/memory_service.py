from __future__ import annotations

from .durable_store import DurableStore
from .governance import MemoryGovernance
from .session_store import SessionStore


class MemoryService:
    def __init__(self) -> None:
        self.session = SessionStore()
        self.durable = DurableStore()
        self.governance = MemoryGovernance()

    def load_context(self, tenant_id: str, user_id: str) -> str:
        recent = self.session.get_recent(tenant_id, user_id)
        facts = self.durable.list_facts(tenant_id)
        parts = [f"RecentTurns={len(recent)}", f"DurableFacts={len(facts)}"]
        return "; ".join(parts)

    def save_turn(self, tenant_id: str, user_id: str, prompt: str, answer: str) -> None:
        self.session.append(tenant_id, user_id, prompt, answer)
        if self.governance.allow_persist(prompt):
            self.durable.save_fact(tenant_id, f"User asked: {prompt[:80]}")
