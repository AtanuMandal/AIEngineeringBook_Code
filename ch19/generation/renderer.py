from __future__ import annotations

from schemas.research_result import ResearchResult


def render_markdown(result: ResearchResult) -> str:
    lines = [
        f"# Research Result ({result.status})",
        "",
        f"**Request ID:** `{result.request_id}`  ",
        f"**Tenant:** `{result.tenant_id}`",
        "",
        "## Summary",
        result.summary,
        "",
        "## Findings",
    ]
    if result.findings:
        lines.extend(f"- {finding}" for finding in result.findings)
    else:
        lines.append("- No findings generated.")
    lines.extend(["", "## Citations"])
    if result.citations:
        lines.extend(
            f"- [{item.title}]({item.url}) — {item.provider}, score={item.score:.2f}"
            for item in result.citations
        )
    else:
        lines.append("- None")

    if result.gaps:
        lines.extend(["", "## Gaps"])
        lines.extend(f"- {gap}" for gap in result.gaps)

    lines.extend(["", f"Decision note: {result.decision_reason}"])
    return "\n".join(lines)
