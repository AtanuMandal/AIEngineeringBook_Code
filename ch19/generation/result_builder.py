from __future__ import annotations

from schemas.research_result import EvidenceItem, ResearchResult
from search.evidence_ranker import RankedEvidence


def build_result(
    request_id: str,
    tenant_id: str,
    status: str,
    decision_reason: str,
    ranked: list[RankedEvidence],
    missing_topics: list[str],
) -> ResearchResult:
    top = ranked[:5]
    findings = [f"{item.hit.title}: {item.hit.snippet}" for item in top[:3]]
    summary = "Compiled enterprise research brief using dry-run sources."
    citations = [
        EvidenceItem(
            title=item.hit.title,
            url=item.hit.url,
            snippet=item.hit.snippet,
            provider=item.hit.provider,
            score=item.score,
        )
        for item in top
    ]
    return ResearchResult(
        request_id=request_id,
        tenant_id=tenant_id,
        status=status,
        summary=summary,
        findings=findings,
        citations=citations,
        gaps=missing_topics,
        decision_reason=decision_reason,
    )
