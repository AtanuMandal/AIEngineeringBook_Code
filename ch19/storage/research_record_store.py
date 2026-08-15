from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from schemas.research_result import ResearchResult


class ResearchRecordStore:
    def __init__(self, file_path: Path) -> None:
        self.file_path = file_path
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, result: ResearchResult) -> None:
        payload = asdict(result)
        payload["generated_at"] = result.generated_at.isoformat()
        with self.file_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload) + "\n")

    def read_all(self) -> list[dict]:
        if not self.file_path.exists():
            return []
        with self.file_path.open("r", encoding="utf-8") as handle:
            return [json.loads(line) for line in handle if line.strip()]
