from __future__ import annotations

from reasoning.reflector import Reflection


def choose_decision(reflection: Reflection, min_confidence: float = 0.35) -> tuple[str, str]:
    if reflection.confidence < min_confidence:
        return "insufficient_evidence", "Average evidence score below policy threshold."
    if reflection.missing_topics:
        return "partial", "Some requested topics are not covered by retrieved evidence."
    return "ready", "Evidence quality and coverage meet minimum thresholds."
