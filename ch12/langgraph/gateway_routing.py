"""
Chapter 12 — Performance Optimization and Cost Engineering

LangGraph example: gateway policy routing with latency/cost controls and fallback.
"""

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class GatewayState(TypedDict):
    prompt: str
    budget_remaining_usd: float
    max_latency_ms: int
    route: Literal["edge-cache", "small-model", "large-model"]
    fallback_used: bool
    estimated_cost_usd: float
    estimated_latency_ms: int
    response: str


def choose_route(state: GatewayState) -> dict[str, object]:
    prompt = state["prompt"].lower()
    if "repeat" in prompt or "faq" in prompt:
        return {"route": "edge-cache"}
    if state["budget_remaining_usd"] < 0.01 or state["max_latency_ms"] < 400:
        return {"route": "small-model"}
    return {"route": "large-model"}


def execute_route(state: GatewayState) -> dict[str, object]:
    catalog = {
        "edge-cache": (0.0000, 80, "Served from gateway cache."),
        "small-model": (0.0004, 280, "Served using low-cost model route."),
        "large-model": (0.0048, 850, "Served using high-capability model route."),
    }
    cost, latency, response = catalog[state["route"]]

    if state["route"] == "small-model" and "deep analysis" in state["prompt"].lower():
        cost, latency, response = catalog["large-model"]
        return {
            "fallback_used": True,
            "estimated_cost_usd": cost,
            "estimated_latency_ms": latency,
            "response": f"Fallback -> {response}",
        }

    return {
        "fallback_used": False,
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

gateway_graph = graph.compile()


if __name__ == "__main__":
    examples = [
        {"prompt": "FAQ repeat question about billing", "budget_remaining_usd": 0.03, "max_latency_ms": 500},
        {"prompt": "Need deep analysis of architecture tradeoffs", "budget_remaining_usd": 0.008, "max_latency_ms": 300},
    ]
    for item in examples:
        result = gateway_graph.invoke(
            {
                "prompt": item["prompt"],
                "budget_remaining_usd": item["budget_remaining_usd"],
                "max_latency_ms": item["max_latency_ms"],
                "route": "small-model",
                "fallback_used": False,
                "estimated_cost_usd": 0.0,
                "estimated_latency_ms": 0,
                "response": "",
            }
        )
        print(f"\nPrompt: {item['prompt']}")
        print(f"Route: {result['route']}, fallback: {result['fallback_used']}")
        print(f"Latency: {result['estimated_latency_ms']} ms, cost: ${result['estimated_cost_usd']}")
        print(f"Response: {result['response']}")

