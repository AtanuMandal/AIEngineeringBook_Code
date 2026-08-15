"""Chapter 18 API scaffold for an enterprise assistant."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass

CHAPTER_ROOT = os.path.dirname(os.path.dirname(__file__))
if CHAPTER_ROOT not in sys.path:
    sys.path.insert(0, CHAPTER_ROOT)

from generation.user_safe_errors import to_user_safe_error
from guardrails.input_filters import sanitize_user_input
from orchestration.assistant_orchestrator import AssistantOrchestrator


@dataclass(frozen=True)
class AssistantRequest:
    tenant_id: str
    user_id: str
    prompt: str


@dataclass(frozen=True)
class AssistantResponse:
    answer: str
    trace_id: str
    status: str = "ok"


def handle_request(request: AssistantRequest) -> AssistantResponse:
    cleaned = sanitize_user_input(request.prompt)
    orchestrator = AssistantOrchestrator()
    outcome = orchestrator.handle_turn(
        tenant_id=request.tenant_id,
        user_id=request.user_id,
        prompt=cleaned,
    )
    return AssistantResponse(answer=outcome["answer"], trace_id=outcome["trace_id"])


if __name__ == "__main__":
    sample = AssistantRequest(
        tenant_id="contoso-finance",
        user_id="u-1001",
        prompt="Summarize unresolved invoice exceptions and draft next actions.",
    )
    try:
        response = handle_request(sample)
        print({"status": response.status, "trace_id": response.trace_id, "answer": response.answer})
    except Exception as exc:  # pragma: no cover - demo safety path
        print(to_user_safe_error(exc))
