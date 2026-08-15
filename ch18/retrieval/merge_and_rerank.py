from __future__ import annotations

from .reranker import rerank


def merge_and_rerank(
    lexical_hits: list[dict[str, object]],
    vector_hits: list[dict[str, object]],
    query: str,
) -> list[dict[str, object]]:
    merged: dict[str, dict[str, object]] = {}
    for hit in lexical_hits + vector_hits:
        doc_id = str(hit["doc_id"])
        if doc_id not in merged:
            merged[doc_id] = hit
        else:
            merged[doc_id]["score"] = float(merged[doc_id].get("score", 0.0)) + float(hit.get("score", 0.0))
            merged[doc_id]["channel"] = "hybrid"
    return rerank(query, list(merged.values()))
