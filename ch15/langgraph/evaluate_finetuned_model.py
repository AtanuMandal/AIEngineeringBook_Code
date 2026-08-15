"""
Evaluate fine-tuned outputs against references with simple offline metrics.
"""

from __future__ import annotations

import json
from difflib import SequenceMatcher
from pathlib import Path
from statistics import mean


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def simulate_candidate(user_text: str) -> str:
    text = user_text.lower()
    if "legal review" in text:
        return "No. Agreements above threshold require legal review and finance sign-off."
    if "token was exposed" in text:
        return "Revoke and rotate credentials immediately, then open an incident with evidence."
    return "Follow approved enterprise policy and route exceptions for review."


def main() -> None:
    base = Path(__file__).parent
    dataset = base / "sample_training_pairs.jsonl"
    manifest = base / "eval_manifest.yaml"
    if not dataset.exists():
        print("sample_training_pairs.jsonl not found.")
        return

    rows: list[dict[str, object]] = []
    with dataset.open("r", encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            messages = record["messages"]
            user = next(msg["content"] for msg in messages if msg["role"] == "user")
            reference = next(msg["content"] for msg in messages if msg["role"] == "assistant")
            candidate = simulate_candidate(user)
            rows.append(
                {
                    "user": user,
                    "reference": reference,
                    "candidate": candidate,
                    "similarity": round(similarity(reference, candidate), 4),
                }
            )

    report = {
        "manifest_path": str(manifest),
        "example_count": len(rows),
        "similarity_avg": round(mean([r["similarity"] for r in rows]), 4) if rows else 0.0,
        "rows": rows,
    }
    out = base / "evaluation_report.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"Evaluated {len(rows)} examples.")
    print(f"Average similarity: {report['similarity_avg']}")
    print(f"Report: {out}")


if __name__ == "__main__":
    main()
