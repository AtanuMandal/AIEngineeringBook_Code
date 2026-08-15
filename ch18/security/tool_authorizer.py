from __future__ import annotations


class ToolAuthorizer:
    def __init__(self) -> None:
        self.allowed_tools: dict[str, set[str]] = {
            "contoso-finance": {"search_kb", "fetch_policy_excerpt"},
            "fabrikam-support": {"search_kb", "create_service_ticket", "fetch_policy_excerpt"},
        }

    def is_allowed(self, tenant_id: str, tool_name: str) -> bool:
        return tool_name in self.allowed_tools.get(tenant_id, {"search_kb"})
