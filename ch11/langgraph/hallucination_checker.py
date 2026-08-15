"""
Chapter 11 — Reliability and Evaluation

Reference-guided hallucination checker for RAG answers.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass


@dataclass
class HallucinationReport:
    answer: str
    supported_claims: list[str]
    unsupported_claims: list[str]
    faithfulness_score: float


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z0-9]+", text.lower()))


def _split_claims(answer: str) -> list[str]:
    claims = [c.strip() for c in re.split(r"[.!?]\s+", answer) if c.strip()]
    return claims


def check_hallucinations(answer: str, retrieved_context: list[str], overlap_threshold: float = 0.4) -> HallucinationReport:
    context_tokens = _tokenize(" ".join(retrieved_context))
    claims = _split_claims(answer)
    supported: list[str] = []
    unsupported: list[str] = []

    for claim in claims:
        claim_tokens = _tokenize(claim)
        if not claim_tokens:
            continue
        overlap = len(claim_tokens & context_tokens) / len(claim_tokens)
        if overlap >= overlap_threshold:
            supported.append(claim)
        else:
            unsupported.append(claim)

    faithfulness = len(supported) / len(claims) if claims else 1.0
    return HallucinationReport(
        answer=answer,
        supported_claims=supported,
        unsupported_claims=unsupported,
        faithfulness_score=round(faithfulness, 4),
    )


if __name__ == "__main__":
    retrieved = [
        "KB-201 says identity must be verified before any MFA reset.",
        "Escalation path requires human support when user impact is high.",
    ]
    candidate = (
        "Identity must be verified before MFA reset. "
        "You can bypass escalation in all high-impact incidents."
    )
    report = check_hallucinations(candidate, retrieved)
    print(json.dumps(report.__dict__, indent=2))
