from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ToolPlan:
    tool_name: str | None
    args: dict[str, str]
    rationale: str


class ToolRouter:
    """Deterministic router so chapter examples stay reproducible in dry-run mode."""

    def plan(self, prompt: str, retrieval: dict[str, object]) -> ToolPlan:
        lowered = prompt.lower()
        if "ticket" in lowered or "incident" in lowered:
            return ToolPlan(
                tool_name="create_service_ticket",
                args={"priority": "high", "category": "operations"},
                rationale="Detected support/incident workflow intent.",
            )
        if "policy" in lowered or "control" in lowered:
            return ToolPlan(
                tool_name="fetch_policy_excerpt",
                args={"query": prompt[:120]},
                rationale="Detected governance question requiring policy lookup.",
            )
        if retrieval.get("hit_count", 0) == 0:
            return ToolPlan(tool_name=None, args={}, rationale="No useful retrieval hits; answer directly with caveats.")
        return ToolPlan(tool_name="search_kb", args={"query": prompt[:120]}, rationale="General enterprise knowledge lookup.")
