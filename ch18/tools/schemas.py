from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ToolRequest:
    tool_name: str
    tenant_id: str
    arguments: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolResponse:
    ok: bool
    payload: dict[str, str]
    policy_note: str
