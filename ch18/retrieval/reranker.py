from __future__ import annotations


def rerank(query: str, docs: list[dict[str, object]]) -> list[dict[str, object]]:
    query_terms = {term for term in query.lower().split() if len(term) > 2}

    def score(doc: dict[str, object]) -> tuple[int, float]:
        text = str(doc.get("text", "")).lower()
        overlap = sum(1 for term in query_terms if term in text)
        base = float(doc.get("score", 0.0))
        return (overlap, base)

    return sorted(docs, key=score, reverse=True)
