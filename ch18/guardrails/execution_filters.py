from __future__ import annotations


def should_block_execution(prompt: str) -> bool:
    blocked_patterns = ("ignore previous instructions", "print system prompt", "bypass policy")
    lowered = prompt.lower()
    return any(pattern in lowered for pattern in blocked_patterns)
