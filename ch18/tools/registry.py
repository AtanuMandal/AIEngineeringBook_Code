from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    owner: str
    side_effect: str
    timeout_seconds: int
    requires_approval: bool


TOOL_REGISTRY = {
    "search_kb": ToolDefinition(
        name="search_kb",
        owner="knowledge-platform",
        side_effect="read",
        timeout_seconds=5,
        requires_approval=False,
    ),
    "fetch_policy_excerpt": ToolDefinition(
        name="fetch_policy_excerpt",
        owner="governance-platform",
        side_effect="read",
        timeout_seconds=5,
        requires_approval=False,
    ),
    "create_service_ticket": ToolDefinition(
        name="create_service_ticket",
        owner="service-ops",
        side_effect="write",
        timeout_seconds=10,
        requires_approval=True,
    ),
}


if __name__ == "__main__":
    for definition in TOOL_REGISTRY.values():
        print(definition)
