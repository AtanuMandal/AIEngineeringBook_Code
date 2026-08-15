from __future__ import annotations


class MemoryGovernance:
    banned_markers = ("ssn", "credit card", "api key", "password")

    def allow_persist(self, text: str) -> bool:
        lowered = text.lower()
        return not any(marker in lowered for marker in self.banned_markers)
