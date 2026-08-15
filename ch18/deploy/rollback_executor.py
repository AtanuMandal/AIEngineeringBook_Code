from __future__ import annotations

import json
from datetime import datetime, timezone


def execute_rollback(service: str, stable_version: str, reason: str) -> dict[str, object]:
    steps = [
        f"Set deployment image for {service} to {stable_version}",
        "Run health and readiness probes",
        "Notify incident channel with rollback summary",
    ]
    return {
        "service": service,
        "stable_version": stable_version,
        "reason": reason,
        "steps": steps,
        "executed_at": datetime.now(timezone.utc).isoformat(),
        "mode": "dry-run",
    }


if __name__ == "__main__":
    print(json.dumps(execute_rollback("enterprise-assistant", "0.0.9", "error-rate spike"), indent=2))
