"""
Chapter 12 — Performance Optimization and Cost Engineering

Compact runner comparing baseline vs optimization controls.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


DATASET = [
    "How do I lower token usage in support automation?",
    "How do I lower token usage in support automation?",
    "Summarize retry policy.",
    "Need deep analysis of model routing tradeoffs for enterprise deployment.",
]

MODEL_PRICE_PER_1K = {"small": 0.0005, "large": 0.0045}


@dataclass
class RunStats:
    strategy: str
    total_cost_usd: float = 0.0
    total_latency_ms: int = 0
    total_prompt_tokens: int = 0
    cache_hits: int = 0


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", text.lower())).strip()


def compress_prompt(text: str) -> str:
    stop_words = {"the", "a", "an", "for", "of", "in", "to", "do", "i", "how"}
    return " ".join([w for w in text.split() if w.lower() not in stop_words])


def token_estimate(text: str) -> int:
    return max(1, int(len(text.split()) * 1.2))


def choose_model(text: str, routed: bool) -> str:
    if not routed:
        return "large"
    return "large" if "analysis" in text.lower() or len(text.split()) > 12 else "small"


def simulate(strategy: str, use_cache: bool, use_routing: bool, use_compression: bool) -> RunStats:
    stats = RunStats(strategy=strategy)
    cache: dict[str, str] = {}

    for prompt in DATASET:
        key = normalize(prompt)
        if use_cache and key in cache:
            stats.cache_hits += 1
            stats.total_latency_ms += 40
            continue

        optimized_prompt = compress_prompt(prompt) if use_compression else prompt
        model = choose_model(optimized_prompt, use_routing)
        prompt_tokens = token_estimate(optimized_prompt) + 20
        completion_tokens = 18
        total_tokens = prompt_tokens + completion_tokens
        cost = (total_tokens / 1000) * MODEL_PRICE_PER_1K[model]
        latency = 260 if model == "small" else 720

        stats.total_prompt_tokens += prompt_tokens
        stats.total_cost_usd += cost
        stats.total_latency_ms += latency
        if use_cache:
            cache[key] = "cached"

    stats.total_cost_usd = round(stats.total_cost_usd, 6)
    return stats


if __name__ == "__main__":
    runs = [
        simulate("baseline", use_cache=False, use_routing=False, use_compression=False),
        simulate("cache_only", use_cache=True, use_routing=False, use_compression=False),
        simulate("route_only", use_cache=False, use_routing=True, use_compression=False),
        simulate("cache_route_compress", use_cache=True, use_routing=True, use_compression=True),
    ]

    print("strategy               cost_usd   latency_ms   prompt_tokens   cache_hits")
    print("-" * 72)
    for run in runs:
        print(
            f"{run.strategy:22} {run.total_cost_usd:9.6f} {run.total_latency_ms:11d} "
            f"{run.total_prompt_tokens:14d} {run.cache_hits:11d}"
        )

