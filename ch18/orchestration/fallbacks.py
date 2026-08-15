from __future__ import annotations


def fallback_answer(reason: str, prompt: str) -> str:
    templates = {
        "tool_not_authorized": "I can summarize the request, but I cannot execute that tool for your tenant.",
        "policy_denied": "I cannot proceed with that request because it conflicts with execution policy.",
        "retrieval_empty": "I did not find trusted context. Please provide more scope or source details.",
    }
    base = templates.get(reason, "I could not complete the request safely.")
    return f"{base} Prompt preview: {prompt[:100]}"
