"""
Chapter 20 — Readiness checklist and release decision.

This script reads readiness gates from readiness_config.yaml (JSON-compatible YAML),
combines them with sample or override metrics, and emits go/conditional_go/no_go.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class GateResult:
    gate_id: str
    metric: str
    operator: str
    target: float
    observed: float
    passed: bool
    required: bool
    weight: float


@dataclass(frozen=True)
class DecisionReport:
    release_name: str
    environment: str
    owner: str
    weighted_score: float
    required_failures: int
    decision: str
    rationale: list[str]
    gate_results: list[GateResult]


def load_config(path: Path) -> dict[str, Any]:
    # readiness_config.yaml is kept JSON-compatible to avoid external YAML dependencies.
    return json.loads(path.read_text(encoding="utf-8"))


def compare(observed: float, operator: str, target: float) -> bool:
    if operator == "<=":
        return observed <= target
    if operator == ">=":
        return observed >= target
    if operator == "<":
        return observed < target
    if operator == ">":
        return observed > target
    if operator == "==":
        return observed == target
    raise ValueError(f"Unsupported operator: {operator}")


def evaluate(config: dict[str, Any], metrics: dict[str, float]) -> DecisionReport:
    gates = config["gates"]
    release = config["release"]
    thresholds = config["decision_thresholds"]

    results: list[GateResult] = []
    weighted_pass = 0.0
    weighted_total = 0.0
    required_failures = 0

    for gate in gates:
        gate_id = str(gate["id"])
        metric = str(gate["metric"])
        operator = str(gate["operator"])
        target = float(gate["target"])
        weight = float(gate.get("weight", 0.0))
        required = bool(gate.get("required", False))

        observed = float(metrics.get(metric, float("inf")))
        passed = compare(observed, operator, target)

        if passed:
            weighted_pass += weight
        weighted_total += weight

        if required and not passed:
            required_failures += 1

        results.append(
            GateResult(
                gate_id=gate_id,
                metric=metric,
                operator=operator,
                target=target,
                observed=observed,
                passed=passed,
                required=required,
                weight=weight,
            )
        )

    weighted_score = (weighted_pass / weighted_total) if weighted_total else 0.0
    rationale: list[str] = []

    if required_failures > 0:
        decision = "no_go"
        rationale.append("One or more required gates failed.")
    elif weighted_score >= float(thresholds["go_min_score"]):
        decision = "go"
        rationale.append("All required gates passed and weighted score meets GO threshold.")
    elif weighted_score >= float(thresholds["conditional_go_min_score"]):
        decision = "conditional_go"
        rationale.append("Required gates passed but score is below full GO threshold.")
    else:
        decision = "no_go"
        rationale.append("Weighted score is below conditional threshold.")

    return DecisionReport(
        release_name=str(release["name"]),
        environment=str(release["environment"]),
        owner=str(release["owner"]),
        weighted_score=round(weighted_score, 4),
        required_failures=required_failures,
        decision=decision,
        rationale=rationale,
        gate_results=results,
    )


def parse_metrics_override(raw: str | None) -> dict[str, float]:
    if not raw:
        return {}
    parsed = json.loads(raw)
    return {str(k): float(v) for k, v in parsed.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate enterprise readiness gates.")
    parser.add_argument(
        "--config",
        default=str(Path(__file__).with_name("readiness_config.yaml")),
        help="Path to readiness config (JSON-compatible YAML).",
    )
    parser.add_argument(
        "--metrics-json",
        default=None,
        help="Optional JSON string of metric overrides, e.g. '{\"regression_rate\":0.08}'.",
    )
    args = parser.parse_args()

    config = load_config(Path(args.config))
    metrics = {str(k): float(v) for k, v in dict(config["sample_metrics"]).items()}
    metrics.update(parse_metrics_override(args.metrics_json))

    report = evaluate(config, metrics)
    payload = asdict(report)

    print(json.dumps(payload, indent=2))
    print(f"\nrelease_decision={report.decision}")


if __name__ == "__main__":
    main()
