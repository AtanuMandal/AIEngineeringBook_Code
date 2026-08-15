"""
Chapter 6 — Context Engineering and Memory

LangGraph example: Retrieval-Augmented Generation (RAG) agent.

Documents are embedded into an in-memory vector store at startup. Each query
retrieves the top-k most relevant chunks, which are injected into the LLM's
context window before generation. This keeps the context focused and grounded
in known content rather than relying on the model's parametric memory.

In production, replace InMemoryVectorStore with a persistent vector database
(e.g. Azure AI Search, Pinecone, or pgvector).
"""

import os
from typing_extensions import TypedDict

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langgraph.graph import END, START, StateGraph


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

# Simulated enterprise knowledge base.
# In production this content would be loaded from a document store or database.
KNOWLEDGE_BASE = [
    Document(
        page_content="All agent actions that modify production state require full audit logging.",
        metadata={"source": "policy-001"},
    ),
    Document(
        page_content=(
            "LLM responses must be validated before being shown to end-users "
            "in regulated industries such as finance and healthcare."
        ),
        metadata={"source": "policy-002"},
    ),
    Document(
        page_content=(
            "Context windows should be kept under 50% of the model's limit "
            "to leave room for tool outputs and retrieved content."
        ),
        metadata={"source": "arch-001"},
    ),
    Document(
        page_content=(
            "Use short-term memory for single-session state and long-term memory "
            "for user preferences and cross-session history."
        ),
        metadata={"source": "arch-002"},
    ),
    Document(
        page_content=(
            "Embeddings must be refreshed whenever the underlying source documents change. "
            "Stale embeddings produce poor retrieval results and silent hallucinations."
        ),
        metadata={"source": "arch-003"},
    ),
    Document(
        page_content=(
            "Apply rate limiting per user and per agent to prevent unexpected cost overruns "
            "during peak load or runaway agent loops."
        ),
        metadata={"source": "ops-001"},
    ),
]

# Build the in-memory store once at startup.
vector_store = InMemoryVectorStore(embeddings)
vector_store.add_documents(KNOWLEDGE_BASE)


class RAGState(TypedDict):
    question: str
    retrieved_context: str
    answer: str


def retrieve(state: RAGState) -> dict:
    """Retrieve the top-3 most relevant documents for the current question."""
    docs = vector_store.similarity_search(state["question"], k=3)
    context = "\n".join(
        f"[{doc.metadata['source']}] {doc.page_content}" for doc in docs
    )
    return {"retrieved_context": context}


def generate(state: RAGState) -> dict:
    """Generate an answer grounded strictly in the retrieved context."""
    prompt = f"""You are an enterprise AI architecture assistant.
Answer using only the context provided. Cite the source identifiers in your answer.
If the context does not cover the question, say so clearly.

Context:
{state['retrieved_context']}

Question: {state['question']}""".strip()

    return {"answer": llm.invoke(prompt).content}


graph = StateGraph(RAGState)
graph.add_node("retrieve", retrieve)
graph.add_node("generate", generate)

graph.add_edge(START, "retrieve")
graph.add_edge("retrieve", "generate")
graph.add_edge("generate", END)

rag_agent = graph.compile()


if __name__ == "__main__":
    questions = [
        "What are the memory design guidelines for agent context windows?",
        "What validation rules apply when deploying agents in regulated industries?",
        "How should I handle embedding freshness in a production system?",
    ]

    for q in questions:
        result = rag_agent.invoke({"question": q, "retrieved_context": "", "answer": ""})
        print(f"Q: {q}")
        print(f"A: {result['answer']}")
        print(f"\nContext used:\n{result['retrieved_context']}")
        print("\n" + "─" * 60 + "\n")
