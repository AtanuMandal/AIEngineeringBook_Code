from __future__ import annotations

from schemas.research_result import ResearchResult


def validate_result(result: ResearchResult, min_citations: int = 2, min_top_score: float = 0.35) -> tuple[bool, list[str]]:
    issues: list[str] = []
    if len(result.citations) < min_citations:
        issues.append(f"Expected at least {min_citations} citations.")
    if result.citations and result.citations[0].score < min_top_score:
        issues.append(f"Top citation score below {min_top_score}.")
    if not result.summary.strip():
        issues.append("Summary is empty.")
    return (len(issues) == 0, issues)
