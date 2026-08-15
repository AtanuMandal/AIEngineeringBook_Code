"""
Chapter 20 — Cost tracking utility.

Uses sample usage data by default and supports optional JSONL input.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class UsageRecord:
    request_id: str
    model: str
    input_tokens: int
    output_tokens: int
    input_cost_per_1k: float
    output_cost_per_1k: float


def load_usage(path: Path | None) -> list[UsageRecord]:
    if path is None:
        return [
            UsageRecord("r-1001", "gpt-4.1-mini", 1200, 300, 0.0004, 0.0016),
            UsageRecord("r-1002", "gpt-4.1-mini", 900, 250, 0.0004, 0.0016),
            UsageRecord("r-1003", "gpt-4.1", 1800, 500, 0.0020, 0.0080),
        ]

    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [UsageRecord(**row) for row in rows]


def record_cost(record: UsageRecord) -> float:
    in_cost = (record.input_tokens / 1000.0) * record.input_cost_per_1k
    out_cost = (record.output_tokens / 1000.0) * record.output_cost_per_1k
    return in_cost + out_cost


def aggregate(records: list[UsageRecord]) -> dict:
    by_model: dict[str, float] = defaultdict(float)
    by_request: list[dict[str, float | str]] = []

    for rec in records:
        total = record_cost(rec)
        by_model[rec.model] += total
        by_request.append({"request_id": rec.request_id, "model": rec.model, "cost_usd": round(total, 6)})

    total_cost = sum(by_model.values())
    return {
        "requests": len(records),
        "total_cost_usd": round(total_cost, 6),
        "by_model_usd": {k: round(v, 6) for k, v in sorted(by_model.items())},
        "by_request": by_request,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Track model usage cost with dry-run-safe defaults.")
    parser.add_argument("--usage-jsonl", default=None, help="Optional JSONL with usage records.")
    args = parser.parse_args()

    path = Path(args.usage_jsonl) if args.usage_jsonl else None
    report = aggregate(load_usage(path))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
