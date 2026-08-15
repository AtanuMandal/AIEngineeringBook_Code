"""
Chapter 12 — Performance Optimization and Cost Engineering

LangGraph example: model routing by task complexity and budget intent.
"""

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class RouteState(TypedDict):
    user_input: str
    complexity: Literal["low", "medium", "high"]
    selected_model: str
    estimated_cost_usd: float
    response: str


MODEL_PRICES_PER_1K = {
    "gpt-4.1-nano": 0.0002,
    "gpt-4.1-mini": 0.0008,
    "gpt-4.1": 0.0060,
}


def estimate_tokens(text: str) -> int:
    return max(1, int(len(text.split()) * 1.3))


def classify_complexity(state: RouteState) -> dict[str, str]:
    text = state["user_input"].lower()
    score = len(text.split())
    if any(word in text for word in ["analyze", "tradeoff", "architecture", "multi-step"]):
        score += 25
    if score < 12:
        complexity: Literal["low", "medium", "high"] = "low"
    elif score < 24:
        complexity = "medium"
    else:
        complexity = "high"
    return {"complexity": complexity}


def choose_model(state: RouteState) -> dict[str, str]:
    mapping = {
        "low": "gpt-4.1-nano",
        "medium": "gpt-4.1-mini",
        "high": "gpt-4.1",
    }
    return {"selected_model": mapping[state["complexity"]]}


def run_model(state: RouteState) -> dict[str, object]:
    tokens = estimate_tokens(state["user_input"]) + 30
    unit_price = MODEL_PRICES_PER_1K[state["selected_model"]]
    estimated_cost = (tokens / 1000) * unit_price
    return {
        "estimated_cost_usd": round(estimated_cost, 6),
        "response": (
            f"[{state['selected_model']}] Recommend token caps, caching, and usage telemetry "
            "for steady cost control."
        ),
    }


graph = StateGraph(RouteState)
graph.add_node("classify_complexity", classify_complexity)
graph.add_node("choose_model", choose_model)
graph.add_node("run_model", run_model)
graph.add_edge(START, "classify_complexity")
graph.add_edge("classify_complexity", "choose_model")
graph.add_edge("choose_model", "run_model")
graph.add_edge("run_model", END)

router_graph = graph.compile()


if __name__ == "__main__":
    prompts = [
        "Summarize this billing FAQ.",
        "Compare routing, caching, and prompt strategies for cost-quality tradeoffs.",
    ]
    for prompt in prompts:
        result = router_graph.invoke(
            {
                "user_input": prompt,
                "complexity": "low",
                "selected_model": "",
                "estimated_cost_usd": 0.0,
                "response": "",
            }
        )
        print(f"\nInput: {prompt}")
        print(f"Complexity: {result['complexity']}")
        print(f"Model: {result['selected_model']}")
        print(f"Estimated cost: ${result['estimated_cost_usd']}")
        print(f"Response: {result['response']}")

