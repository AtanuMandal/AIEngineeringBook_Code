from __future__ import annotations


def build_context_bundle(docs: list[dict[str, object]], max_chars: int = 700) -> str:
    lines: list[str] = []
    used = 0
    for doc in docs:
        line = f"[{doc['doc_id']}] {doc['text']}"
        if used + len(line) > max_chars:
            break
        lines.append(line)
        used += len(line)
    return "\n".join(lines) if lines else "No trusted context retrieved."
