"""
Chapter 17 — Multi-Agent Runtime and Enterprise Orchestration

LangGraph-aligned utility example: AI operating-system control plane for governed capability execution.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class CapabilityRequest:
    tenant_id: str
    objective: str
    requested_capability: str
    risk_level: Literal["low", "medium", "high"]


CAPABILITY_REGISTRY = {
    "knowledge.search": {"owner": "platform-search", "requires_approval": False},
    "tool.sql.read": {"owner": "data-governance", "requires_approval": False},
    "tool.crm.update": {"owner": "sales-ops", "requires_approval": True},
    "workflow.payment.release": {"owner": "finance-control", "requires_approval": True},
}


def evaluate_request(req: CapabilityRequest) -> dict[str, str]:
    capability = CAPABILITY_REGISTRY.get(req.requested_capability)
    if not capability:
        return {
            "decision": "deny",
            "reason": f"Unknown capability '{req.requested_capability}'.",
            "next_step": "Register capability with owner and policy metadata.",
        }

    approval_required = capability["requires_approval"] or req.risk_level == "high"
    return {
        "decision": "approve-with-gate" if approval_required else "approve",
        "owner": capability["owner"],
        "objective": req.objective,
        "tenant_id": req.tenant_id,
        "next_step": (
            "Create approval ticket and wait for approver sign-off."
            if approval_required
            else "Schedule execution in standard automation lane."
        ),
    }


if __name__ == "__main__":
    requests = [
        CapabilityRequest(
            tenant_id="contoso-finance",
            objective="Reconcile high-value disbursement anomalies",
            requested_capability="workflow.payment.release",
            risk_level="high",
        ),
        CapabilityRequest(
            tenant_id="fabrikam-support",
            objective="Summarize recurring ticket incidents",
            requested_capability="knowledge.search",
            risk_level="low",
        ),
    ]

    for req in requests:
        print(json.dumps(evaluate_request(req), indent=2))
