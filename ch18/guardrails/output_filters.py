from __future__ import annotations

from .response_filter import enforce_response_policy


def apply_output_filters(text: str) -> str:
    filtered = enforce_response_policy(text)
    filtered = filtered.replace("OPENAI_API_KEY", "[SECRET]")
    return filtered
