"""
Chapter 12 — Performance Optimization and Cost Engineering

LangGraph example: semantic cache + prompt cache style optimization.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


@dataclass
class CacheEntry:
    prompt: str
    response: str
    prompt_tokens: int
    completion_tokens: int


class CacheState(TypedDict):
    user_input: str
    normalized: str
    cache_hit: bool
    similarity: float
    response: str
    prompt_tokens: int
    completion_tokens: int


CACHE: list[CacheEntry] = [
    CacheEntry(
        prompt="how can i optimize prompt tokens for customer support bot",
        response="Use shorter system prompts, reusable templates, and strict output schemas.",
        prompt_tokens=28,
        completion_tokens=16,
    ),
    CacheEntry(
        prompt="best way to lower llm costs in production",
        response="Route simple requests to smaller models and cache repetitive answers.",
        prompt_tokens=22,
        completion_tokens=14,
    ),
]


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", text.lower())).strip()


def estimate_tokens(text: str) -> int:
    return max(1, int(len(text.split()) * 1.25))


def jaccard(a: str, b: str) -> float:
    a_words = set(a.split())
    b_words = set(b.split())
    if not a_words or not b_words:
        return 0.0
    return len(a_words & b_words) / len(a_words | b_words)


def normalize_input(state: CacheState) -> dict[str, str]:
    return {"normalized": normalize(state["user_input"])}


def lookup_cache(state: CacheState) -> dict[str, object]:
    best_entry: CacheEntry | None = None
    best_score = 0.0
    for entry in CACHE:
        score = jaccard(state["normalized"], entry.prompt)
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_entry and best_score >= 0.55:
        return {
            "cache_hit": True,
            "similarity": round(best_score, 3),
            "response": best_entry.response,
            "prompt_tokens": 0,
            "completion_tokens": 1,
        }

    return {"cache_hit": False, "similarity": round(best_score, 3)}


def route_on_cache(state: CacheState) -> Literal["cached_result", "model_call"]:
    return "cached_result" if state["cache_hit"] else "model_call"


def cached_result(_: CacheState) -> dict[str, object]:
    return {}


def model_call(state: CacheState) -> dict[str, object]:
    optimized_prompt = (
        "You are a cost-aware assistant. Respond in <= 1 sentence.\n"
        f"User: {state['user_input']}"
    )
    return {
        "response": (
            "Use prompt compression, semantic caching, model routing, and strict token budgets "
            "to reduce production spend."
        ),
        "prompt_tokens": estimate_tokens(optimized_prompt),
        "completion_tokens": estimate_tokens("brief answer"),
    }


graph = StateGraph(CacheState)
graph.add_node("normalize_input", normalize_input)
graph.add_node("lookup_cache", lookup_cache)
graph.add_node("cached_result", cached_result)
graph.add_node("model_call", model_call)

graph.add_edge(START, "normalize_input")
graph.add_edge("normalize_input", "lookup_cache")
graph.add_conditional_edges("lookup_cache", route_on_cache)
graph.add_edge("cached_result", END)
graph.add_edge("model_call", END)

cache_graph = graph.compile()


if __name__ == "__main__":
    samples = [
        "How can I optimize prompt tokens for a customer-support bot?",
        "What controls should I use for LLM costs this quarter?",
    ]
    for sample in samples:
        result = cache_graph.invoke(
            {
                "user_input": sample,
                "normalized": "",
                "cache_hit": False,
                "similarity": 0.0,
                "response": "",
                "prompt_tokens": 0,
                "completion_tokens": 0,
            }
        )
        print(f"\nInput: {sample}")
        print(f"Cache hit: {result['cache_hit']} (similarity={result['similarity']})")
        print(f"Tokens (prompt/completion): {result['prompt_tokens']}/{result['completion_tokens']}")
        print(f"Response: {result['response']}")

