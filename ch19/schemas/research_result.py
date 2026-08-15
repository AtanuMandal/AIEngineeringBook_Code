from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class EvidenceItem:
    title: str
    url: str
    snippet: str
    provider: str
    score: float


@dataclass(frozen=True)
class ResearchResult:
    request_id: str
    tenant_id: str
    status: str
    summary: str
    findings: list[str] = field(default_factory=list)
    citations: list[EvidenceItem] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)
    decision_reason: str = ""
    generated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
