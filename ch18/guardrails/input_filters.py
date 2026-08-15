from __future__ import annotations


def sanitize_user_input(prompt: str) -> str:
    cleaned = " ".join(prompt.split())
    return cleaned.replace("```", "`")[:4000]
