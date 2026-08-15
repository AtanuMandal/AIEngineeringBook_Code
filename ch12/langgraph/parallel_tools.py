"""
Chapter 12 — Performance Optimization and Cost Engineering

LangGraph example: parallel tool execution for latency reduction.
"""

from __future__ import annotations

import asyncio
import time
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class ParallelState(TypedDict):
    query: str
    tool_results: list[str]
    elapsed_ms: int
    summary: str


async def search_docs(query: str) -> str:
    await asyncio.sleep(0.25)
    return f"Docs: use short prompts for '{query}'."


async def check_usage(query: str) -> str:
    await asyncio.sleep(0.35)
    return f"Usage: repeated asks detected for '{query}', cache candidate=true."


async def lookup_pricing(_: str) -> str:
    await asyncio.sleep(0.20)
    return "Pricing: small model $0.15/1M in, large model $3.00/1M in."


def run_parallel_tools(state: ParallelState) -> dict[str, object]:
    async def gather_results() -> list[str]:
        return await asyncio.gather(
            search_docs(state["query"]),
            check_usage(state["query"]),
            lookup_pricing(state["query"]),
        )

    started = time.perf_counter()
    results = asyncio.run(gather_results())
    elapsed = int((time.perf_counter() - started) * 1000)
    return {"tool_results": results, "elapsed_ms": elapsed}


def summarize(state: ParallelState) -> dict[str, str]:
    return {"summary": " | ".join(state["tool_results"])}


graph = StateGraph(ParallelState)
graph.add_node("run_parallel_tools", run_parallel_tools)
graph.add_node("summarize", summarize)
graph.add_edge(START, "run_parallel_tools")
graph.add_edge("run_parallel_tools", "summarize")
graph.add_edge("summarize", END)

parallel_graph = graph.compile()


if __name__ == "__main__":
    result = parallel_graph.invoke(
        {"query": "invoice assistant", "tool_results": [], "elapsed_ms": 0, "summary": ""}
    )
    print(f"Elapsed: {result['elapsed_ms']} ms")
    print(f"Summary: {result['summary']}")

