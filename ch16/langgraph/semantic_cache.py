"""
Chapter 16 — Enterprise Retrieval and Agent Orchestration

LangGraph example: semantic cache with policy-version keying and TTL controls.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


@dataclass
class CacheEntry:
    normalized_query: str
    response: str
    policy_version: str
    expires_at: float


class CacheState(TypedDict):
    query: str
    policy_version: str
    normalized_query: str
    cache_hit: bool
    response: str


CACHE: list[CacheEntry] = [
    CacheEntry(
        normalized_query="customer asks for eu data retention policy",
        response="Retention policy: 24 months encrypted at rest with regional residency controls.",
        policy_version="2026.1",
        expires_at=time.time() + 3600,
    )
]


def normalize_query(state: CacheState) -> dict[str, str]:
    normalized = " ".join(state["query"].lower().replace("?", "").split())
    return {"normalized_query": normalized}


def lookup_cache(state: CacheState) -> dict[str, object]:
    now = time.time()
    for entry in CACHE:
        if entry.expires_at < now:
            continue
        overlap = jaccard(entry.normalized_query, state["normalized_query"])
        if overlap >= 0.70 and entry.policy_version == state["policy_version"]:
            return {"cache_hit": True, "response": entry.response}
    return {"cache_hit": False}


def route(state: CacheState) -> str:
    return "cached" if state["cache_hit"] else "generate"


def cached(_: CacheState) -> dict[str, object]:
    return {}


def generate(state: CacheState) -> dict[str, str]:
    response = (
        f"Generated response for '{state['query']}' using policy {state['policy_version']} and fresh retrieval context."
    )
    CACHE.append(
        CacheEntry(
            normalized_query=state["normalized_query"],
            response=response,
            policy_version=state["policy_version"],
            expires_at=time.time() + 1800,
        )
    )
    return {"response": response}


def jaccard(left: str, right: str) -> float:
    left_set = set(left.split())
    right_set = set(right.split())
    if not left_set or not right_set:
        return 0.0
    return len(left_set & right_set) / len(left_set | right_set)


graph = StateGraph(CacheState)
graph.add_node("normalize_query", normalize_query)
graph.add_node("lookup_cache", lookup_cache)
graph.add_node("cached", cached)
graph.add_node("generate", generate)
graph.add_edge(START, "normalize_query")
graph.add_edge("normalize_query", "lookup_cache")
graph.add_conditional_edges("lookup_cache", route)
graph.add_edge("cached", END)
graph.add_edge("generate", END)

cache_graph = graph.compile()


if __name__ == "__main__":
    queries = [
        ("Customer asks for EU data retention policy?", "2026.1"),
        ("Give me current onboarding controls for vendor risk.", "2026.1"),
    ]

    for query, policy_version in queries:
        result = cache_graph.invoke(
            {
                "query": query,
                "policy_version": policy_version,
                "normalized_query": "",
                "cache_hit": False,
                "response": "",
            }
        )
        print(f"\nQuery: {query}")
        print(f"Cache hit: {result['cache_hit']}")
        print("Response:", result["response"])
