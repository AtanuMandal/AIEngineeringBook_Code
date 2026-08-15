"""
Prepare and validate training pairs for Chapter 15 examples.
"""

from __future__ import annotations

import json
from pathlib import Path


def validate_record(record: dict, index: int) -> list[str]:
    errors: list[str] = []
    messages = record.get("messages")
    if not isinstance(messages, list) or len(messages) < 3:
        errors.append(f"row {index}: expected at least 3 chat messages")
        return errors
    roles = [m.get("role") for m in messages]
    if roles[0] != "system" or roles[-1] != "assistant":
        errors.append(f"row {index}: expected first role=system and last role=assistant")
    for i, msg in enumerate(messages):
        if not isinstance(msg.get("content"), str) or not msg["content"].strip():
            errors.append(f"row {index}: message {i} has empty content")
    return errors


def main() -> None:
    base = Path(__file__).parent
    source = base / "sample_training_pairs.jsonl"
    out = base / "prepared_training_pairs.jsonl"

    rows: list[dict] = []
    issues: list[str] = []
    with source.open("r", encoding="utf-8") as handle:
        for idx, line in enumerate(handle, start=1):
            record = json.loads(line)
            issues.extend(validate_record(record, idx))
            rows.append(record)

    if issues:
        print("Validation failed:")
        for issue in issues:
            print(f"- {issue}")
        return

    with out.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Validated {len(rows)} records.")
    print(f"Prepared file: {out}")


if __name__ == "__main__":
    main()
