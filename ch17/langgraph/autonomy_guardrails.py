"""
Chapter 17 — Future of Agentic AI

Dry-run guardrail sequence for autonomous actions.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ActionProposal:
    action: str
    tenant: str
    risk_score: int
    side_effect: bool
    human_approval: bool


def evaluate(proposal: ActionProposal) -> str:
    if proposal.risk_score >= 80:
        return "block"
    if proposal.side_effect and not proposal.human_approval:
        return "require_approval"
    if proposal.tenant != "enterprise-prod":
        return "allow-with-warning"
    return "allow"


if __name__ == "__main__":
    proposals = [
        ActionProposal("rotate-keys", "enterprise-prod", 92, True, False),
        ActionProposal("summarize-backlog", "enterprise-prod", 20, False, False),
        ActionProposal("replay-shadow-traffic", "staging", 45, True, True),
    ]
    for proposal in proposals:
        print(f"{proposal.action}: {evaluate(proposal)}")
