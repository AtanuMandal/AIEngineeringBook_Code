"""
Chapter 20 — Regression evaluator for baseline vs candidate responses.

Dry-run-safe by default with in-script sample records.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class EvalRecord:
    case_id: str
    expected: str
    baseline: str
    candidate: str


def exact_match(a: str, b: str) -> bool:
    return a.strip().lower() == b.strip().lower()


def load_records(path: Path | None) -> list[EvalRecord]:
    if path is None:
        return [
            EvalRecord("invoice-routing", "route to ap queue", "route to ap queue", "route to ap queue"),
            EvalRecord("customer-escalation", "create sev2 ticket", "create sev2 ticket", "create sev3 ticket"),
            EvalRecord("legal-hold", "notify legal team", "notify legal team", "notify legal team"),
            EvalRecord("policy-question", "cite approved policy excerpt", "cite approved policy excerpt", "cite unapproved policy excerpt"),
        ]

    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [EvalRecord(**row) for row in rows]


def evaluate(records: list[EvalRecord]) -> dict:
    baseline_hits = sum(exact_match(r.baseline, r.expected) for r in records)
    candidate_hits = sum(exact_match(r.candidate, r.expected) for r in records)

    baseline_acc = baseline_hits / len(records)
    candidate_acc = candidate_hits / len(records)
    regression_rate = max(0.0, baseline_acc - candidate_acc)

    degraded = [r.case_id for r in records if exact_match(r.baseline, r.expected) and not exact_match(r.candidate, r.expected)]

    return {
        "cases": len(records),
        "baseline_accuracy": round(baseline_acc, 4),
        "candidate_accuracy": round(candidate_acc, 4),
        "regression_rate": round(regression_rate, 4),
        "degraded_cases": degraded,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate candidate regressions against a baseline.")
    parser.add_argument("--records-jsonl", default=None, help="Optional JSONL with case_id/expected/baseline/candidate.")
    args = parser.parse_args()

    path = Path(args.records_jsonl) if args.records_jsonl else None
    report = evaluate(load_records(path))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
