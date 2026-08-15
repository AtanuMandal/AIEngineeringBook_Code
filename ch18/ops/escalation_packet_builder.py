from __future__ import annotations

import json


def build_escalation_packet(incident_id: str, tenant_id: str, summary: str) -> dict[str, str | list[str]]:
    return {
        "incident_id": incident_id,
        "tenant_id": tenant_id,
        "summary": summary,
        "required_fields": ["timeline", "impact", "mitigation", "owner"],
        "handoff_channel": "#ops-escalations",
    }


if __name__ == "__main__":
    print(json.dumps(build_escalation_packet("INC-1024", "contoso-finance", "Guardrail violation trend detected"), indent=2))
