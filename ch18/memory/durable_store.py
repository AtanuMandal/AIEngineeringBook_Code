from __future__ import annotations


class DurableStore:
    """Simple in-memory stand-in for a persistent system (SQL/NoSQL/object store)."""

    def __init__(self) -> None:
        self._facts: dict[str, list[str]] = {}

    def save_fact(self, tenant_id: str, fact: str) -> None:
        self._facts.setdefault(tenant_id, []).append(fact)

    def list_facts(self, tenant_id: str, limit: int = 5) -> list[str]:
        return self._facts.get(tenant_id, [])[-limit:]
