from __future__ import annotations


def enforce_response_policy(text: str) -> str:
    if "internal-only" in text.lower():
        return text.replace("internal-only", "[REDACTED]")
    return text
