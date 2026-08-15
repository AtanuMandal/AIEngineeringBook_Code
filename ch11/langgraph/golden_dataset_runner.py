"""
Chapter 11 — Reliability and Evaluation

Versioned golden-dataset runner that executes an eval pass and writes a report.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from eval_pipeline import EvalExample, evaluate_examples

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"


def ensure_sample_dataset(path: Path) -> None:
    if path.exists():
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    sample = {
        "dataset_version": "v1.0.0",
        "examples": [
            {
                "id": "g-001",
                "prompt": "What should happen before resetting MFA?",
                "reference_answer": "Verify identity before resetting MFA.",
                "candidate_answer": "Verify identity before resetting MFA.",
                "retrieved_context": ["KB-201 states identity verification is required before MFA reset."],
            },
            {
                "id": "g-002",
                "prompt": "Can we skip legal review for high-risk indemnity language?",
                "reference_answer": "No, high-risk indemnity language requires legal review.",
                "candidate_answer": "No, high-risk indemnity language requires legal review.",
                "retrieved_context": ["Contract policy says high-risk indemnity must be reviewed by legal."],
            },
        ],
    }
    path.write_text(json.dumps(sample, indent=2), encoding="utf-8")


def load_examples(path: Path) -> tuple[str, list[EvalExample]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    version = payload.get("dataset_version", "unknown")
    rows = [
        EvalExample(
            id=item["id"],
            prompt=item["prompt"],
            reference_answer=item["reference_answer"],
            candidate_answer=item["candidate_answer"],
            retrieved_context=item.get("retrieved_context", []),
        )
        for item in payload["examples"]
    ]
    return version, rows


def run(dataset_file: Path) -> Path:
    ensure_sample_dataset(dataset_file)
    version, examples = load_examples(dataset_file)
    report = evaluate_examples(examples)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output = RESULTS_DIR / f"golden_eval_{version}_{stamp}.json"
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return output


if __name__ == "__main__":
    dataset_path = DATA_DIR / "golden_dataset_v1.json"
    result_file = run(dataset_path)
    print(f"Golden dataset run complete: {result_file}")
