from __future__ import annotations

from schemas.research_request import ResearchRequest


def rewrite_queries(request: ResearchRequest) -> list[str]:
    topic = request.topic.strip()
    objective = request.objective.strip()
    constraints = ", ".join(request.constraints) if request.constraints else "enterprise controls"

    return [
        f"{topic} overview {objective}",
        f"{topic} implementation checklist {constraints}",
        f"{topic} risks and mitigations for {request.tenant_id}",
    ]
