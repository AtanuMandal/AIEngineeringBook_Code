"""
Chapter 12 — Performance Optimization and Cost Engineering

LangGraph example: streaming partial updates early to improve perceived latency.
"""

from __future__ import annotations

import time
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class StreamingState(TypedDict):
    user_input: str
    draft: str
    final: str


def draft_response(state: StreamingState) -> dict[str, str]:
    return {"draft": f"Drafting cost plan for: {state['user_input']}"}


def finalize_response(state: StreamingState) -> dict[str, str]:
    return {
        "final": (
            "Final plan: 1) compress prompts, 2) enable semantic cache, "
            "3) route easy requests to cheaper models, 4) enforce budget guardrails."
        )
    }


graph = StateGraph(StreamingState)
graph.add_node("draft_response", draft_response)
graph.add_node("finalize_response", finalize_response)
graph.add_edge(START, "draft_response")
graph.add_edge("draft_response", "finalize_response")
graph.add_edge("finalize_response", END)

streaming_graph = graph.compile()


def stream_text(text: str, delay: float = 0.04) -> None:
    for token in text.split():
        print(token, end=" ", flush=True)
        time.sleep(delay)
    print()


if __name__ == "__main__":
    initial_state: StreamingState = {"user_input": "Q3 support automation", "draft": "", "final": ""}
    print("Graph updates:")
    for event in streaming_graph.stream(initial_state, stream_mode="updates"):
        print(event)

    result = streaming_graph.invoke(initial_state)
    print("\nToken stream preview:")
    stream_text(result["final"])

