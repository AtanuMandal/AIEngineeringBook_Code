"""
Dry-run-safe adapter training planner for enterprise fine-tuning workflows.
"""

from __future__ import annotations

import json
from pathlib import Path


def build_training_plan(dataset_rows: int) -> dict[str, object]:
    epochs = 3 if dataset_rows < 500 else 2
    return {
        "strategy": "lora-adapter",
        "target_modules": ["q_proj", "v_proj", "o_proj"],
        "rank": 8,
        "learning_rate": 2e-4,
        "epochs": epochs,
        "batch_size": 8,
        "estimated_gpu_hours": round(dataset_rows * epochs * 0.0009, 2),
        "guardrails": ["eval gate >= 0.8", "human review for high-risk domains", "rollback-ready checkpoint"],
    }


def main() -> None:
    base = Path(__file__).parent
    prepared = base / "prepared_training_pairs.jsonl"
    if not prepared.exists():
        print("prepared_training_pairs.jsonl not found. Run prepare_training_data.py first.")
        return

    row_count = sum(1 for _ in prepared.open("r", encoding="utf-8"))
    plan = build_training_plan(row_count)
    plan_path = base / "adapter_training_plan.json"
    plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")

    print("Adapter training plan generated (dry-run).")
    print(f"Rows: {row_count}")
    print(f"Plan: {plan_path}")


if __name__ == "__main__":
    main()
