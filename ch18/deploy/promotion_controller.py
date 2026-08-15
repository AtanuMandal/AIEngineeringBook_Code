from __future__ import annotations

import json
from datetime import datetime, timezone


def plan_promotion(current_ring: str, error_rate: float) -> dict[str, str | bool]:
    if error_rate > 0.03:
        return {
            "promote": False,
            "reason": "Error rate above threshold; hold rollout and investigate.",
            "checked_at": datetime.now(timezone.utc).isoformat(),
        }

    next_ring = {"dev": "staging", "staging": "prod", "prod": "prod"}.get(current_ring, "dev")
    return {
        "promote": current_ring != "prod",
        "next_ring": next_ring,
        "reason": "SLOs healthy in dry-run sample telemetry.",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    print(json.dumps(plan_promotion("staging", error_rate=0.012), indent=2))
