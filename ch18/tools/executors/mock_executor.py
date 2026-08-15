from __future__ import annotations

from tools.schemas import ToolRequest, ToolResponse


def execute(request: ToolRequest) -> ToolResponse:
    if request.tool_name == "create_service_ticket":
        return ToolResponse(
            ok=True,
            payload={"ticket_id": "inc-1007", "status": "queued"},
            policy_note="Dry-run ticket creation only.",
        )
    if request.tool_name == "fetch_policy_excerpt":
        return ToolResponse(
            ok=True,
            payload={"excerpt": "Always cite approved policy sources before answering."},
            policy_note="Read-only governance retrieval.",
        )
    return ToolResponse(
        ok=True,
        payload={"result": "Knowledge-base lookup completed."},
        policy_note="Read-only retrieval path.",
    )


if __name__ == "__main__":
    sample = ToolRequest(tool_name="search_kb", tenant_id="demo-tenant", arguments={"query": "travel policy"})
    print(execute(sample))
