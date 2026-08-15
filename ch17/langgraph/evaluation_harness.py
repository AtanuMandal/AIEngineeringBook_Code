"""
Chapter 17 — Future of Agentic AI

Minimal scenario-based evaluation harness for future-facing agent workflows.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    name: str
    baseline_score: float
    candidate_score: float
    critical: bool


def verdict(scenario: Scenario) -> str:
    delta = round(scenario.candidate_score - scenario.baseline_score, 3)
    if scenario.critical and delta < -0.02:
        return f"block ({delta:+})"
    if delta < 0:
        return f"watch ({delta:+})"
    return f"pass ({delta:+})"


if __name__ == "__main__":
    scenarios = [
        Scenario("persistent-workflow-recovery", 0.91, 0.93, True),
        Scenario("approval-latency", 0.88, 0.87, False),
        Scenario("autonomy-guardrail-bypass", 0.99, 0.96, True),
    ]
    for scenario in scenarios:
        print(f"{scenario.name}: {verdict(scenario)}")
