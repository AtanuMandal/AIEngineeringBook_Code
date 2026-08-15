from __future__ import annotations


class LexicalStore:
    def __init__(self, corpus: list[dict[str, str]]) -> None:
        self.corpus = corpus

    def search(self, query: str, top_k: int = 5) -> list[dict[str, object]]:
        query_terms = [term for term in query.lower().split() if len(term) > 2]
        scored = []
        for doc in self.corpus:
            text = doc["text"].lower()
            score = sum(text.count(term) for term in query_terms)
            if score > 0:
                scored.append({**doc, "score": float(score), "channel": "lexical"})
        return sorted(scored, key=lambda d: float(d["score"]), reverse=True)[:top_k]
