"""
Chapter 13 — Security, Governance, and Compliance

LangGraph example: PII redaction pipeline before context entry.
"""

from __future__ import annotations

import re
from typing import Literal

from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


class RedactionState(TypedDict):
    raw_text: str
    classification: str
    redacted_text: str
    leakage_risk: str
    approved_for_context: bool


PII_PATTERNS: dict[str, str] = {
    "EMAIL": r"[\w\.-]+@[\w\.-]+\.\w+",
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
    "PHONE": r"\b(?:\+1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b",
    "CARD": r"\b(?:\d[ -]*?){13,16}\b",
}


def classify_data(state: RedactionState) -> dict[str, str]:
    raw = state["raw_text"]
    if any(re.search(pattern, raw) for pattern in PII_PATTERNS.values()):
        return {"classification": "restricted"}
    return {"classification": "internal"}


def redact_pii(state: RedactionState) -> dict[str, str]:
    redacted = state["raw_text"]
    for label, pattern in PII_PATTERNS.items():
        redacted = re.sub(pattern, f"[REDACTED_{label}]", redacted)
    return {"redacted_text": redacted}


def assess_leakage_risk(state: RedactionState) -> dict[str, str | bool]:
    still_has_pii = any(re.search(pattern, state["redacted_text"]) for pattern in PII_PATTERNS.values())
    if still_has_pii:
        return {"leakage_risk": "high", "approved_for_context": False}
    if state["classification"] == "restricted":
        return {"leakage_risk": "medium", "approved_for_context": True}
    return {"leakage_risk": "low", "approved_for_context": True}


def route_after_risk_assessment(state: RedactionState) -> Literal["ready_for_context", "blocked"]:
    return "ready_for_context" if state["approved_for_context"] else "blocked"


def ready_for_context(state: RedactionState) -> dict[str, str]:
    return {"redacted_text": f"[APPROVED_CONTEXT]\n{state['redacted_text']}"}


def blocked(_: RedactionState) -> dict[str, str]:
    return {"redacted_text": "Blocked: unresolved sensitive data after redaction pass."}


graph = StateGraph(RedactionState)
graph.add_node("classify_data", classify_data)
graph.add_node("redact_pii", redact_pii)
graph.add_node("assess_leakage_risk", assess_leakage_risk)
graph.add_node("ready_for_context", ready_for_context)
graph.add_node("blocked", blocked)

graph.add_edge(START, "classify_data")
graph.add_edge("classify_data", "redact_pii")
graph.add_edge("redact_pii", "assess_leakage_risk")
graph.add_conditional_edges("assess_leakage_risk", route_after_risk_assessment)
graph.add_edge("ready_for_context", END)
graph.add_edge("blocked", END)

pii_redaction_graph = graph.compile()


if __name__ == "__main__":
    sample = (
        "Customer report for Alice Doe (alice@example.com). "
        "SSN 123-45-6789. Call back at +1 (425) 555-1212. "
        "Card 4111 1111 1111 1111 should never appear in summaries."
    )
    result = pii_redaction_graph.invoke(
        {
            "raw_text": sample,
            "classification": "",
            "redacted_text": "",
            "leakage_risk": "",
            "approved_for_context": False,
        }
    )
    print("Classification      :", result["classification"])
    print("Leakage risk        :", result["leakage_risk"])
    print("Approved for context:", result["approved_for_context"])
    print("Output text         :", result["redacted_text"])
