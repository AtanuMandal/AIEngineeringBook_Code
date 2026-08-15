"""
Chapter 10 — AI System Design Patterns

LangGraph example: research and analysis agent.

The graph simulates a small research workflow: gather source material, analyze
it critically, and then produce a structured Markdown report. The reporting step
uses Pydantic output so the final artifact is predictable and easy to consume.
"""

import os

from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class ResearchState(TypedDict):
    research_question: str
    search_results: list[str]
    analysis: str
    structured_report: str


class ResearchReport(BaseModel):
    title: str
    key_findings: list[str] = Field(default_factory=list)
    confidence: str
    limitations: str
    recommendations: list[str] = Field(default_factory=list)


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)
reporter_llm = llm.with_structured_output(ResearchReport)


def searcher(state: ResearchState) -> dict[str, list[str]]:
    question = state["research_question"]
    results = [
        f"Survey data suggests enterprises start with internal assistants and workflow copilots for: {question}",
        "Regulated industries adopt agentic systems first in review-heavy, human-supervised processes.",
        "Common patterns include tool grounding, approval checkpoints, and strong observability layers.",
        "Many deployments remain hybrid: autonomous within safe boundaries, assisted for high-impact actions.",
    ]
    print("[searcher] collected 4 mock search results.")
    return {"search_results": results}


def analyzer(state: ResearchState) -> dict[str, str]:
    prompt = f"""
    Analyze the search results below. Identify patterns, caveats, and what an
    enterprise reader should and should not conclude from them.

    Question:
    {state["research_question"]}

    Results:
    {state["search_results"]}
    """.strip()
    analysis = llm.invoke(prompt).content
    print("[analyzer] produced critical analysis.")
    return {"analysis": analysis}


def reporter(state: ResearchState) -> dict[str, str]:
    report = reporter_llm.invoke(
        f"""
        Create a structured research report for this question:
        {state["research_question"]}

        Search results:
        {state["search_results"]}

        Analysis:
        {state["analysis"]}
        """.strip()
    )
    markdown = "\n".join(
        [
            f"# {report.title}",
            "",
            "## Key Findings",
            *[f"- {item}" for item in report.key_findings],
            "",
            f"**Confidence:** {report.confidence}",
            "",
            "## Limitations",
            report.limitations,
            "",
            "## Recommendations",
            *[f"- {item}" for item in report.recommendations],
        ]
    )
    print("[reporter] built structured Markdown report.")
    return {"structured_report": markdown}


graph = StateGraph(ResearchState)
graph.add_node("searcher", searcher)
graph.add_node("analyzer", analyzer)
graph.add_node("reporter", reporter)

graph.add_edge(START, "searcher")
graph.add_edge("searcher", "analyzer")
graph.add_edge("analyzer", "reporter")
graph.add_edge("reporter", END)

research_graph = graph.compile()


if __name__ == "__main__":
    result = research_graph.invoke(
        {
            "research_question": "What are the current enterprise adoption patterns for agentic AI systems?",
            "search_results": [],
            "analysis": "",
            "structured_report": "",
        }
    )
    print(result["structured_report"])

