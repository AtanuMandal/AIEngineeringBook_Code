from __future__ import annotations


class VectorStore:
    """Toy semantic search approximation for deterministic sample output."""

    def __init__(self, corpus: list[dict[str, str]]) -> None:
        self.corpus = corpus

    def search(self, query: str, top_k: int = 5) -> list[dict[str, object]]:
        query_tokens = set(query.lower().split())
        scored = []
        for doc in self.corpus:
            doc_tokens = set(doc["text"].lower().split())
            overlap = len(query_tokens & doc_tokens)
            if overlap:
                score = overlap / max(1, len(query_tokens))
                scored.append({**doc, "score": round(score, 3), "channel": "vector"})
        return sorted(scored, key=lambda d: float(d["score"]), reverse=True)[:top_k]
