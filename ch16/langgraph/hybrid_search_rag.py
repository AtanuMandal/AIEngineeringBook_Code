"""
Chapter 16 — Enterprise Retrieval and Agent Orchestration

LangGraph example: hybrid search RAG with reciprocal-rank fusion.
"""

from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


KNOWLEDGE_BASE = [
    "Incident runbooks require owner, SLA, and rollback steps.",
    "Regulated workloads should keep customer data in region and enforce retention policy.",
    "Hybrid retrieval combines keyword precision and semantic recall for better grounding.",
    "SRE scorecards track latency, error budget burn, and MTTR by service.",
]


class RagState(TypedDict):
    query: str
    lexical_hits: list[str]
    semantic_hits: list[str]
    fused_hits: list[str]
    answer: str


def lexical_retrieve(state: RagState) -> dict[str, object]:
    terms = set(state["query"].lower().split())
    scored = []
    for doc in KNOWLEDGE_BASE:
        overlap = len(terms & set(doc.lower().split()))
        if overlap:
            scored.append((overlap, doc))
    scored.sort(reverse=True)
    return {"lexical_hits": [doc for _, doc in scored[:3]]}


def semantic_retrieve(state: RagState) -> dict[str, object]:
    intent_terms = {"grounding", "hybrid", "retrieval", "latency", "policy", "sre", "runbooks"}
    scored = []
    query_terms = set(state["query"].lower().split())
    for doc in KNOWLEDGE_BASE:
        doc_terms = set(doc.lower().split())
        semantic_overlap = len((query_terms | intent_terms) & doc_terms)
        scored.append((semantic_overlap, doc))
    scored.sort(reverse=True)
    return {"semantic_hits": [doc for _, doc in scored[:3]]}


def fuse_results(state: RagState) -> dict[str, object]:
    scores: dict[str, float] = {}
    for rank, doc in enumerate(state["lexical_hits"], start=1):
        scores[doc] = scores.get(doc, 0.0) + (1.0 / (rank + 50))
    for rank, doc in enumerate(state["semantic_hits"], start=1):
        scores[doc] = scores.get(doc, 0.0) + (1.0 / (rank + 50))

    fused = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    return {"fused_hits": [doc for doc, _ in fused[:3]]}


def generate_answer(state: RagState) -> dict[str, str]:
    top = state["fused_hits"][:2]
    answer = "Grounded recommendation: " + " ".join(top)
    return {"answer": answer}


graph = StateGraph(RagState)
graph.add_node("lexical_retrieve", lexical_retrieve)
graph.add_node("semantic_retrieve", semantic_retrieve)
graph.add_node("fuse_results", fuse_results)
graph.add_node("generate_answer", generate_answer)
graph.add_edge(START, "lexical_retrieve")
graph.add_edge("lexical_retrieve", "semantic_retrieve")
graph.add_edge("semantic_retrieve", "fuse_results")
graph.add_edge("fuse_results", "generate_answer")
graph.add_edge("generate_answer", END)

rag_graph = graph.compile()


if __name__ == "__main__":
    sample_query = "How should we use hybrid retrieval and policy controls for regulated runbooks?"
    result = rag_graph.invoke(
        {
            "query": sample_query,
            "lexical_hits": [],
            "semantic_hits": [],
            "fused_hits": [],
            "answer": "",
        }
    )
    print("Query:", sample_query)
    print("Lexical hits:", result["lexical_hits"])
    print("Semantic hits:", result["semantic_hits"])
    print("Fused hits:", result["fused_hits"])
    print("Answer:", result["answer"])
