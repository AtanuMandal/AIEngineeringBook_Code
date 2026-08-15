from __future__ import annotations


class SessionStore:
    def __init__(self) -> None:
        self._store: dict[tuple[str, str], list[dict[str, str]]] = {}

    def append(self, tenant_id: str, user_id: str, prompt: str, answer: str) -> None:
        key = (tenant_id, user_id)
        self._store.setdefault(key, []).append({"prompt": prompt, "answer": answer})

    def get_recent(self, tenant_id: str, user_id: str, limit: int = 3) -> list[dict[str, str]]:
        return self._store.get((tenant_id, user_id), [])[-limit:]
