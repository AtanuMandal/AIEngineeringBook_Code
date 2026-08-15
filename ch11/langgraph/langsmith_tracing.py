"""
Chapter 11 — Reliability and Evaluation

Minimal LangSmith tracing wrapper for evaluation runs.
"""

from __future__ import annotations

import json
import os

from eval_pipeline import EvalExample, evaluate_examples

try:
    from langsmith import traceable
except ImportError:
    # Keeps script runnable even when LangSmith is not installed.
    def traceable(*_args, **_kwargs):  # type: ignore
        def _decorator(func):
            return func

        return _decorator


@traceable(name="ch11-load-eval-examples")
def load_examples() -> list[EvalExample]:
    return [
        EvalExample(
            id="trace-001",
            prompt="Summarize MFA reset policy.",
            reference_answer="Identity verification is required before MFA reset.",
            candidate_answer="Identity verification is required before MFA reset.",
            retrieved_context=["Policy: verify identity before MFA reset."],
        )
    ]


@traceable(name="ch11-run-eval-pipeline")
def run_traced_eval() -> dict:
    return evaluate_examples(load_examples())


if __name__ == "__main__":
    if not os.getenv("LANGSMITH_API_KEY"):
        print("LANGSMITH_API_KEY not set; running with no-op tracing.")
    print(json.dumps(run_traced_eval(), indent=2))
