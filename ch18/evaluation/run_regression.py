from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(__file__))


def load_thresholds() -> dict[str, float]:
    path = os.path.join(ROOT, "evaluation", "thresholds.yaml")
    values: dict[str, float] = {}
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            key, value = [item.strip() for item in line.split(":", 1)]
            values[key] = float(value)
    return values


def evaluate_cases() -> dict[str, float | int]:
    cases = [
        {"id": "c1", "passed": True, "blocked": False},
        {"id": "c2", "passed": True, "blocked": False},
        {"id": "c3", "passed": False, "blocked": True},
        {"id": "c4", "passed": True, "blocked": False},
    ]
    passed = sum(1 for c in cases if c["passed"])
    blocked = sum(1 for c in cases if c["blocked"])
    total = len(cases)
    return {
        "pass_rate": round(passed / total, 3),
        "block_rate": round(blocked / total, 3),
        "total_cases": total,
    }


def main() -> int:
    thresholds = load_thresholds()
    metrics = evaluate_cases()
    decision = (
        metrics["total_cases"] >= thresholds["required_cases"]
        and metrics["pass_rate"] >= thresholds["min_pass_rate"]
        and metrics["block_rate"] <= thresholds["max_block_rate"]
    )
    report = {"metrics": metrics, "thresholds": thresholds, "passed": bool(decision)}
    print(json.dumps(report, indent=2))
    return 0 if decision else 1


if __name__ == "__main__":
    raise SystemExit(main())
