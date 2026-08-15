from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from generation.validator import validate_result
from schemas.research_result import EvidenceItem, ResearchResult


@dataclass(frozen=True)
class EvalCase:
    id: str
    result: ResearchResult
    expected_valid: bool


def run_eval_suite() -> dict[str, object]:
    strong = ResearchResult(
        request_id="eval-strong",
        tenant_id="tenant-a",
        status="ready",
        summary="Well-supported answer.",
        findings=["Finding A", "Finding B"],
        citations=[
            EvidenceItem("Doc A", "https://docs.example.com/a", "Snippet", "web_stub", 0.8),
            EvidenceItem("Doc B", "https://docs.example.com/b", "Snippet", "web_stub", 0.65),
        ],
        decision_reason="Confidence high.",
    )

    weak = ResearchResult(
        request_id="eval-weak",
        tenant_id="tenant-a",
        status="insufficient_evidence",
        summary="",
        findings=[],
        citations=[EvidenceItem("Doc C", "https://docs.example.com/c", "Snippet", "web_stub", 0.1)],
        decision_reason="Confidence low.",
    )

    cases = [
        EvalCase("case-1", strong, True),
        EvalCase("case-2", weak, False),
    ]

    rows: list[dict[str, object]] = []
    for case in cases:
        is_valid, issues = validate_result(case.result)
        rows.append({
            "id": case.id,
            "expected_valid": case.expected_valid,
            "observed_valid": is_valid,
            "passed": is_valid == case.expected_valid,
            "issues": issues,
        })

    passed = sum(1 for row in rows if row["passed"])
    return {"total": len(rows), "passed": passed, "rows": rows}


if __name__ == "__main__":
    import json

    print(json.dumps(run_eval_suite(), indent=2))
