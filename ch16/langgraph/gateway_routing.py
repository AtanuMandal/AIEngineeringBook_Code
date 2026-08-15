"""
Chapter 16 — Enterprise Retrieval and Agent Orchestration

LangGraph example: policy-aware gateway routing for enterprise RAG traffic.
"""

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class GatewayState(TypedDict):
    prompt: str
    user_region: str
    contains_sensitive_data: bool
    budget_remaining_usd: float
    max_latency_ms: int
    route: Literal["regional-index", "standard-rag", "premium-rag"]
    estimated_cost_usd: float
    estimated_latency_ms: int
    response: str


def choose_route(state: GatewayState) -> dict[str, object]:
    if state["contains_sensitive_data"] and state["user_region"].lower() in {"eu", "uk"}:
        return {"route": "regional-index"}

    if state["budget_remaining_usd"] < 0.01 or state["max_latency_ms"] <= 350:
        return {"route": "standard-rag"}

    return {"route": "premium-rag"}


def execute_route(state: GatewayState) -> dict[str, object]:
    route_profiles = {
        "regional-index": (0.0011, 320, "Routed to data-residency index with strict compliance filters."),
        "standard-rag": (0.0006, 240, "Routed to standard retrieval tier optimized for cost and latency."),
        "premium-rag": (0.0039, 780, "Routed to premium retrieval with deeper context expansion."),
    }
    cost, latency, response = route_profiles[state["route"]]

    return {
        "estimated_cost_usd": cost,
        "estimated_latency_ms": latency,
        "response": response,
    }


graph = StateGraph(GatewayState)
graph.add_node("choose_route", choose_route)
graph.add_node("execute_route", execute_route)
graph.add_edge(START, "choose_route")
graph.add_edge("choose_route", "execute_route")
graph.add_edge("execute_route", END)

routing_graph = graph.compile()


if __name__ == "__main__":
    scenarios = [
        {
            "prompt": "Summarize customer complaint trends for Germany.",
            "user_region": "EU",
            "contains_sensitive_data": True,
            "budget_remaining_usd": 0.04,
            "max_latency_ms": 450,
        },
        {
            "prompt": "Draft a quick answer for FAQ retry policy.",
            "user_region": "US",
            "contains_sensitive_data": False,
            "budget_remaining_usd": 0.005,
            "max_latency_ms": 300,
        },
        {
            "prompt": "Perform deep root-cause synthesis across last quarter incidents.",
            "user_region": "US",
            "contains_sensitive_data": False,
            "budget_remaining_usd": 0.06,
            "max_latency_ms": 1200,
        },
    ]

    for scenario in scenarios:
        result = routing_graph.invoke(
            {
                **scenario,
                "route": "standard-rag",
                "estimated_cost_usd": 0.0,
                "estimated_latency_ms": 0,
                "response": "",
            }
        )
        print(f"\nPrompt: {scenario['prompt']}")
        print(f"Route: {result['route']}")
        print(f"Latency: {result['estimated_latency_ms']} ms | Cost: ${result['estimated_cost_usd']:.4f}")
        print(f"Response: {result['response']}")
