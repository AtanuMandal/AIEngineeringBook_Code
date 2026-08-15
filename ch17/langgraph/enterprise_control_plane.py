"""
Chapter 17 — Future of Agentic AI

Conceptual enterprise control-plane sketch connecting governed agent workflows
to business KPIs.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal
import json


@dataclass(frozen=True)
class WorkflowUnit:
    workflow_name: str
    routing_policy: str
    requires_approval: bool
    checkpoint_store: str
    kpi: str
    owner_team: str


def classify_promotion(unit: WorkflowUnit) -> Literal["pilot", "guarded-scale", "broad-scale"]:
    if unit.requires_approval:
        return "pilot"
    if "margin" in unit.kpi.lower() or "cycle" in unit.kpi.lower():
        return "guarded-scale"
    return "broad-scale"


if __name__ == "__main__":
    units = [
        WorkflowUnit(
            workflow_name="vendor-onboarding",
            routing_policy="risk-aware-hybrid",
            requires_approval=True,
            checkpoint_store="sqlserver://agent-runtime",
            kpi="cycle-time reduction",
            owner_team="procurement-platform",
        ),
        WorkflowUnit(
            workflow_name="knowledge-assistant",
            routing_policy="cost-tiered",
            requires_approval=False,
            checkpoint_store="postgres://session-memory",
            kpi="self-service deflection",
            owner_team="workplace-ai",
        ),
    ]
    shaped = [
        {
            **asdict(unit),
            "promotion_stage": classify_promotion(unit),
            "trace_key": f"{unit.owner_team}:{unit.workflow_name}",
        }
        for unit in units
    ]
    print(json.dumps(shaped, indent=2))
