from __future__ import annotations

from orchestration.tool_router import ToolPlan


def generate_response(prompt: str, retrieval_context: str, memory_context: str, tool_plan: ToolPlan) -> str:
    lines = [
        "Enterprise Assistant (dry-run)",
        f"Intent: {prompt[:120]}",
        f"Tool Plan: {tool_plan.tool_name or 'none'} ({tool_plan.rationale})",
        f"Memory: {memory_context}",
        "Context:",
        retrieval_context or "No context available.",
        "Suggested Next Step: Validate with domain owner before automation side-effects.",
    ]
    return "\n".join(lines)
