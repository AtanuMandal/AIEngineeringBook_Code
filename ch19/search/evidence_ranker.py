from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from tools.web_search_tool import SearchHit


@dataclass(frozen=True)
class RankedEvidence:
    hit: SearchHit
    score: float


def rank_evidence(query: str, hits: list[SearchHit]) -> list[RankedEvidence]:
    q_terms = set(query.lower().split())
    ranked: list[RankedEvidence] = []
    for hit in hits:
        text = f"{hit.title} {hit.snippet}".lower()
        overlap = len([t for t in q_terms if t in text])
        freshness = 0.05 if (datetime.now(timezone.utc) - hit.published_at).days <= 7 else 0.0
        score = min(1.0, overlap / max(len(q_terms), 1) + freshness)
        ranked.append(RankedEvidence(hit=hit, score=round(score, 4)))
    return sorted(ranked, key=lambda item: item.score, reverse=True)
