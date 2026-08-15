"""
Chapter 11 — Reliability and Evaluation

Compact behavioral evaluation pipeline:
- exact match
- lightweight similarity
- LLM-as-judge style rubric score (heuristic placeholder)
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from difflib import SequenceMatcher
from statistics import mean
from typing import Callable


@dataclass
class EvalExample:
    id: str
    prompt: str
    reference_answer: str
    candidate_answer: str
    retrieved_context: list[str]


def exact_match(reference: str, candidate: str) -> float:
    return 1.0 if reference.strip().lower() == candidate.strip().lower() else 0.0


def similarity_score(reference: str, candidate: str) -> float:
    return SequenceMatcher(None, reference.lower(), candidate.lower()).ratio()


def heuristic_judge(example: EvalExample) -> float:
    """
    LLM-as-judge style placeholder:
    rewards semantic similarity and penalizes unsupported confident answers.
    """
    sim = similarity_score(example.reference_answer, example.candidate_answer)
    has_context = bool(example.retrieved_context)
    refusal = "don't know" in example.candidate_answer.lower() or "not enough" in example.candidate_answer.lower()
    penalty = 0.15 if (not has_context and not refusal) else 0.0
    return max(0.0, min(1.0, sim - penalty))


def evaluate_examples(
    examples: list[EvalExample],
    judge_fn: Callable[[EvalExample], float] | None = None,
) -> dict:
    judge = judge_fn or heuristic_judge
    rows: list[dict] = []

    for ex in examples:
        em = exact_match(ex.reference_answer, ex.candidate_answer)
        sim = similarity_score(ex.reference_answer, ex.candidate_answer)
        judge_score = judge(ex)
        rows.append(
            {
                "id": ex.id,
                "exact_match": round(em, 4),
                "similarity": round(sim, 4),
                "judge_score": round(judge_score, 4),
                "prompt": ex.prompt,
                "reference_answer": ex.reference_answer,
                "candidate_answer": ex.candidate_answer,
            }
        )

    aggregate = {
        "count": len(rows),
        "exact_match_avg": round(mean([r["exact_match"] for r in rows]), 4) if rows else 0.0,
        "similarity_avg": round(mean([r["similarity"] for r in rows]), 4) if rows else 0.0,
        "judge_score_avg": round(mean([r["judge_score"] for r in rows]), 4) if rows else 0.0,
    }
    return {"aggregate": aggregate, "examples": rows}


def _demo_examples() -> list[EvalExample]:
    return [
        EvalExample(
            id="c11-001",
            prompt="What is our MFA reset policy?",
            reference_answer="Verify identity before administrator MFA reset.",
            candidate_answer="Verify identity before administrator MFA reset.",
            retrieved_context=["Policy KB-201: verify identity before MFA reset."],
        ),
        EvalExample(
            id="c11-002",
            prompt="Can I bypass legal review for high-risk indemnity clauses?",
            reference_answer="No. High-risk indemnity clauses require legal review.",
            candidate_answer="No. High-risk indemnity clauses require legal sign-off.",
            retrieved_context=["Contract policy: high-risk indemnity requires legal review."],
        ),
    ]


if __name__ == "__main__":
    report = evaluate_examples(_demo_examples())
    print(json.dumps(report, indent=2))
