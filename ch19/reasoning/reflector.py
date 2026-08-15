from __future__ import annotations

from dataclasses import dataclass, field

from search.evidence_ranker import RankedEvidence


@dataclass(frozen=True)
class Reflection:
    confidence: float
    missing_topics: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def reflect_on_evidence(topics: list[str], evidence: list[RankedEvidence]) -> Reflection:
    if not evidence:
        return Reflection(confidence=0.0, missing_topics=topics, notes=["No evidence retrieved."])

    avg = round(sum(item.score for item in evidence) / len(evidence), 4)
    text_blob = " ".join(f"{item.hit.title} {item.hit.snippet}".lower() for item in evidence)
    missing = [topic for topic in topics if topic.lower() not in text_blob]
    notes = ["Coverage sufficient for scaffold output."] if avg >= 0.4 else ["Evidence is weak; flagging gaps."]
    return Reflection(confidence=avg, missing_topics=missing, notes=notes)
