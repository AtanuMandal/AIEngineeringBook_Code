from __future__ import annotations

from .context_builder import build_context_bundle
from .hybrid_retriever import HybridRetriever
from .index_builder import SampleIndexBuilder
from .merge_and_rerank import merge_and_rerank


def run_retrieval_pipeline(prompt: str, tenant_id: str) -> dict[str, object]:
    builder = SampleIndexBuilder()
    corpus = builder.load_corpus(tenant_id)
    retriever = HybridRetriever(corpus)
    lexical_hits, vector_hits = retriever.retrieve(prompt)
    ranked_hits = merge_and_rerank(lexical_hits, vector_hits, prompt)
    context = build_context_bundle(ranked_hits)
    return {
        "context": context,
        "hit_count": len(ranked_hits),
        "top_doc_ids": [d["doc_id"] for d in ranked_hits[:3]],
    }
