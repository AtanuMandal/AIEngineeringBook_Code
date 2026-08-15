from __future__ import annotations


class SampleIndexBuilder:
    """In-memory corpus builder for chapter demos (swap with real indexing pipelines later)."""

    def load_corpus(self, tenant_id: str) -> list[dict[str, str]]:
        return [
            {
                "doc_id": f"{tenant_id}-policy-001",
                "text": "Invoice exception policy: triage severity, assign owner, resolve in 48 hours.",
                "source": "policy/wiki",
            },
            {
                "doc_id": f"{tenant_id}-runbook-002",
                "text": "Incident runbook: collect logs, isolate scope, notify on-call, open ticket.",
                "source": "runbook/ops",
            },
            {
                "doc_id": f"{tenant_id}-kb-003",
                "text": "Escalation matrix: finance analyst to finance admin to controller.",
                "source": "kb/support",
            },
        ]
