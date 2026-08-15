"""
Chapter 8 — Planning, Reasoning, and Reflection

LangGraph example: self-critique and reflection loop.

The graph drafts a technical design document, critiques it with structured
feedback, and then revises it until the critique says the draft is strong
enough or a maximum revision count is reached. This shows how deliberate
agents can improve quality by inserting reflection between generation steps.
"""

import os
from typing import Literal

from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class ReflectionState(TypedDict):
    goal: str
    draft: str
    critique: str
    revision_count: int
    final_output: str


class CritiqueResult(BaseModel):
    needs_revision: bool = Field(..., description="Whether the draft still needs work.")
    issues: list[str] = Field(default_factory=list, description="Specific weaknesses in the draft.")
    suggestions: list[str] = Field(default_factory=list, description="Concrete improvements to apply.")


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)
critic_llm = llm.with_structured_output(CritiqueResult)


def drafter(state: ReflectionState) -> dict[str, str]:
    prompt = f"""
    Write a concise technical design document for the following enterprise goal.
    Include sections for architecture, data flow, safety controls, and rollout.

    Goal:
    {state["goal"]}
    """.strip()
    draft = llm.invoke(prompt).content
    print(f"\n[drafter] Created draft for revision {state['revision_count']}.")
    return {"draft": draft}


def critic(state: ReflectionState) -> dict[str, str | int]:
    prompt = f"""
    Review the draft below as a principal architect.
    Be strict about missing risks, incomplete controls, and unrealistic assumptions.

    Goal:
    {state["goal"]}

    Draft:
    {state["draft"]}
    """.strip()
    critique = critic_llm.invoke(prompt)
    critique_text = (
        f"needs_revision={critique.needs_revision}\n"
        f"issues={critique.issues}\n"
        f"suggestions={critique.suggestions}"
    )
    print(f"[critic] needs_revision={critique.needs_revision} | issues={len(critique.issues)}")
    return {
        "critique": critique_text,
        "final_output": state["draft"] if not critique.needs_revision or state["revision_count"] >= 3 else "",
    }


def reviser(state: ReflectionState) -> dict[str, str | int]:
    prompt = f"""
    Revise the draft using the critique below.
    Preserve what works, but fix the weaknesses explicitly.

    Goal:
    {state["goal"]}

    Current draft:
    {state["draft"]}

    Critique:
    {state["critique"]}
    """.strip()
    revised = llm.invoke(prompt).content
    next_revision = state["revision_count"] + 1
    print(f"[reviser] Applied revision {next_revision}.")
    return {"draft": revised, "revision_count": next_revision}


def should_revise(state: ReflectionState) -> Literal["reviser", "__end__"]:
    needs_revision = "needs_revision=True" in state["critique"]
    if needs_revision and state["revision_count"] < 3:
        return "reviser"
    return "__end__"


graph = StateGraph(ReflectionState)
graph.add_node("drafter", drafter)
graph.add_node("critic", critic)
graph.add_node("reviser", reviser)

graph.add_edge(START, "drafter")
graph.add_edge("drafter", "critic")
graph.add_conditional_edges("critic", should_revise)
graph.add_edge("reviser", "critic")

reflection_agent = graph.compile()


if __name__ == "__main__":
    initial_state: ReflectionState = {
        "goal": "Write a technical design document for an AI-powered customer support system",
        "draft": "",
        "critique": "",
        "revision_count": 0,
        "final_output": "",
    }
    result = reflection_agent.invoke(initial_state)
    print("\n=== Final Output ===")
    print(result["final_output"] or result["draft"])
    print("\n=== Last Critique ===")
    print(result["critique"])

