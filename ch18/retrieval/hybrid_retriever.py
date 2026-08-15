from __future__ import annotations

from .lexical_store import LexicalStore
from .vector_store import VectorStore


class HybridRetriever:
    def __init__(self, corpus: list[dict[str, str]]) -> None:
        self.lexical = LexicalStore(corpus)
        self.vector = VectorStore(corpus)

    def retrieve(self, query: str) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
        lexical_hits = self.lexical.search(query, top_k=4)
        vector_hits = self.vector.search(query, top_k=4)
        return lexical_hits, vector_hits
