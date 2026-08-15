"""
Chapter 11 — Reliability and Evaluation

Turns evaluation output into a compact continuous-improvement queue.
"""

from __future__ import annotations

import json
from pathlib import Path

RESULTS_DIR = Path(__file__).resolve().parent / "results"


def latest_report() -> Path | None:
    files = sorted(RESULTS_DIR.glob("golden_eval_*.json"))
    return files[-1] if files else None


def build_improvement_queue(report_path: Path) -> dict:
    report = json.loads(report_path.read_text(encoding="utf-8"))
    weak_cases = []
    for item in report.get("examples", []):
        weak = item["judge_score"] < 0.8 or item["exact_match"] < 1.0
        if not weak:
            continue

        action = "prompt_tuning"
        if item["similarity"] < 0.7:
            action = "retrieval_tuning"
        if "don't know" not in item["candidate_answer"].lower() and item["similarity"] < 0.5:
            action = "hallucination_guardrail"

        weak_cases.append(
            {
                "id": item["id"],
                "priority": "high" if item["judge_score"] < 0.6 else "medium",
                "recommended_action": action,
                "notes": f"judge={item['judge_score']}, similarity={item['similarity']}",
            }
        )

    queue = {"source_report": str(report_path), "items": weak_cases}
    queue_path = RESULTS_DIR / "improvement_queue.json"
    queue_path.write_text(json.dumps(queue, indent=2), encoding="utf-8")
    return queue


if __name__ == "__main__":
    report = latest_report()
    if not report:
        print("No report found. Run golden_dataset_runner.py first.")
    else:
        queue = build_improvement_queue(report)
        print(json.dumps(queue, indent=2))
