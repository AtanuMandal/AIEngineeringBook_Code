from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone


@dataclass
class IdempotencyLedger:
    ttl_minutes: int = 60
    _entries: dict[str, datetime] = field(default_factory=dict)

    def claim(self, key: str) -> bool:
        self.prune_expired()
        if key in self._entries:
            return False
        self._entries[key] = datetime.now(timezone.utc)
        return True

    def prune_expired(self) -> None:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=self.ttl_minutes)
        stale = [k for k, ts in self._entries.items() if ts < cutoff]
        for key in stale:
            del self._entries[key]
