"""
Chapter 17 — Multi-Agent Runtime and Enterprise Orchestration

LangGraph-aligned utility example: collaboration policy matrix for agent-role action authorization.
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PolicyRow:
    role: str
    agent: str
    action: str
    allowed: bool
    escalation_group: str


def load_matrix(path: Path) -> list[PolicyRow]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return [
            PolicyRow(
                role=row["role"],
                agent=row["agent"],
                action=row["action"],
                allowed=row["allowed"].strip().lower() == "true",
                escalation_group=row["escalation_group"],
            )
            for row in reader
        ]


def authorize(
    matrix: list[PolicyRow], *, role: str, agent: str, action: str
) -> dict[str, str]:
    for row in matrix:
        if row.role == role and row.agent == agent and row.action == action:
            if row.allowed:
                return {"decision": "allow", "escalation_group": "not-required"}
            return {
                "decision": "deny",
                "escalation_group": row.escalation_group,
                "reason": "Role cannot perform this action without escalation.",
            }
    return {
        "decision": "deny",
        "escalation_group": "policy-admin",
        "reason": "No policy row found; default deny.",
    }


if __name__ == "__main__":
    matrix = load_matrix(Path(__file__).with_name("collaboration_policy_matrix.csv"))
    checks = [
        ("analyst", "planner-agent", "create_plan"),
        ("analyst", "executor-agent", "release_payment"),
        ("finance_admin", "executor-agent", "release_payment"),
    ]
    for role, agent, action in checks:
        decision = authorize(matrix, role=role, agent=agent, action=action)
        print(json.dumps({"role": role, "agent": agent, "action": action, **decision}, indent=2))
