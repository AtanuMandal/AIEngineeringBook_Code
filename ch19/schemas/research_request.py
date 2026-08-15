from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class ResearchRequest:
    request_id: str
    tenant_id: str
    user_id: str
    topic: str
    objective: str
    constraints: list[str] = field(default_factory=list)
    max_results: int = 5
    requested_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def normalized_terms(self) -> list[str]:
        base = f"{self.topic} {self.objective}".lower().split()
        return sorted(set(token.strip('.,:;!?') for token in base if token.strip()))
