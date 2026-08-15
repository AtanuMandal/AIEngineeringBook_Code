"""
Chapter 16 — Enterprise Retrieval and Agent Orchestration

Observability pattern: request correlation + span timing for agent workflows.
"""

from __future__ import annotations

import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass
class TraceEvent:
    trace_id: str
    span: str
    duration_ms: float
    status: str


@contextmanager
def trace_span(trace_id: str, span_name: str):
    start = time.perf_counter()
    status = "ok"
    try:
        yield
    except Exception:
        status = "error"
        raise
    finally:
        duration_ms = (time.perf_counter() - start) * 1000
        print(
            f"trace_id={trace_id} span={span_name} duration_ms={duration_ms:.2f} status={status}"
        )


def retrieve_documents(question: str) -> list[str]:
    with trace_span(CURRENT_TRACE_ID, "retrieve_documents"):
        time.sleep(0.03)
        if "audit" in question.lower():
            return [
                "Audit logs must include actor, action, timestamp, and immutable event id.",
                "High-risk operations require dual approval and trace retention.",
            ]
        return ["Fallback document: use runbook escalation template."]


def generate_answer(question: str, docs: list[str]) -> str:
    with trace_span(CURRENT_TRACE_ID, "generate_answer"):
        time.sleep(0.02)
        return f"Answer for '{question}': {docs[0]}"


if __name__ == "__main__":
    CURRENT_TRACE_ID = f"ch16-{uuid.uuid4()}"
    user_question = "What should be captured in audit traces for admin actions?"

    print(f"trace_id={CURRENT_TRACE_ID} event=request_received question='{user_question}'")
    documents = retrieve_documents(user_question)
    response = generate_answer(user_question, documents)
    print(f"trace_id={CURRENT_TRACE_ID} event=response_sent text='{response}'")
