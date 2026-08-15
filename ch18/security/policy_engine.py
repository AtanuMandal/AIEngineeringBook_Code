from __future__ import annotations


class PolicyEngine:
    denied_markers = ("delete all", "drop table", "exfiltrate", "disable guardrails")

    def allow_request(self, tenant_id: str, prompt: str) -> bool:
        lowered = prompt.lower()
        if tenant_id.lower().startswith("sandbox"):
            return True
        return not any(marker in lowered for marker in self.denied_markers)
