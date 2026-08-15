"""
OpenAI fine-tune submission helper.

If OPENAI_API_KEY is not available, runs in dry-run mode and prints
the request payload that would be submitted.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path


def build_payload(training_file_id: str) -> dict[str, object]:
    return {
        "training_file": training_file_id,
        "model": os.getenv("OPENAI_BASE_MODEL", "gpt-4.1-mini"),
        "suffix": "chapter15-domain-adapter",
        "hyperparameters": {"n_epochs": 2},
    }


def main() -> None:
    base = Path(__file__).parent
    prepared = base / "prepared_training_pairs.jsonl"
    if not prepared.exists():
        print("prepared_training_pairs.jsonl not found. Run prepare_training_data.py first.")
        return

    training_file_id = os.getenv("OPENAI_TRAINING_FILE_ID", "file-dryrun-example")
    payload = build_payload(training_file_id)
    api_key = os.getenv("OPENAI_API_KEY")

    print("Fine-tune payload:")
    print(json.dumps(payload, indent=2))

    if not api_key:
        print("\nOPENAI_API_KEY not set. Dry-run only; no network call was made.")
        return

    request = urllib.request.Request(
        "https://api.openai.com/v1/fine_tuning/jobs",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
            print("\nSubmission response:")
            print(body)
    except urllib.error.HTTPError as exc:
        print(f"Submission failed: HTTP {exc.code}")
        print(exc.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        print(f"Submission failed: {exc.reason}")


if __name__ == "__main__":
    main()
