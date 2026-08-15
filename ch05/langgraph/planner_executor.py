"""
Chapter 5 — Architecture of Agentic Systems

LangGraph example: Planner → Executor → Evaluator with a conditional re-plan loop.

This is the core agentic loop pattern: the agent plans, acts, evaluates the
quality of its output, and replans if the result falls below the threshold.
The loop is bounded by a maximum attempt count to prevent runaway execution.
"""

import os
from typing_extensions import TypedDict

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from langgraph.graph import END, START, StateGraph


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)

MAX_ATTEMPTS = 3
QUALITY_THRESHOLD = 4  # Score out of 5 required to exit the loop


class EvaluationResult(BaseModel):
    score: int = Field(ge=1, le=5, description="Quality score: 1 = poor, 5 = excellent.")
    feedback: str = Field(description="One sentence explaining the score.")


class AgentState(TypedDict):
    goal: str
    plan: str
    result: str
    evaluation: str
    score: int
    attempts: int


def planner(state: AgentState) -> dict:
    """Decompose the goal into a numbered step-by-step execution plan."""
    prior_feedback = state.get("evaluation", "")
    feedback_section = (
        f"\nThe previous attempt scored {state['score']}/5. Feedback: {prior_feedback}"
        if prior_feedback
        else ""
    )
    prompt = f"""Create a concise step-by-step plan to achieve the goal below.
Return 3 to 5 numbered steps only. Be specific and actionable.{feedback_section}

Goal: {state['goal']}""".strip()

    return {
        "plan": llm.invoke(prompt).content,
        "attempts": state.get("attempts", 0) + 1,
    }


def executor(state: AgentState) -> dict:
    """Execute the plan and produce a concrete result."""
    prompt = f"""Follow the plan below and produce a concrete, detailed result.
Be specific — name components, patterns, and trade-offs.

Plan:
{state['plan']}

Goal: {state['goal']}""".strip()

    return {"result": llm.invoke(prompt).content}


def evaluator(state: AgentState) -> dict:
    """Score the result against the goal and provide improvement feedback."""
    eval_llm = llm.with_structured_output(EvaluationResult)
    scored: EvaluationResult = eval_llm.invoke(
        f"""Evaluate whether this result fully achieves the goal.
Score 1 (poor) to 5 (excellent). Give one sentence of actionable feedback.

Goal: {state['goal']}

Result:
{state['result']}""".strip()
    )
    return {"score": scored.score, "evaluation": scored.feedback}


def should_replan(state: AgentState) -> str:
    """Exit if quality is good enough or the attempt limit is reached."""
    if state["score"] >= QUALITY_THRESHOLD or state.get("attempts", 0) >= MAX_ATTEMPTS:
        return "done"
    return "replan"


graph = StateGraph(AgentState)
graph.add_node("planner", planner)
graph.add_node("executor", executor)
graph.add_node("evaluator", evaluator)

graph.add_edge(START, "planner")
graph.add_edge("planner", "executor")
graph.add_edge("executor", "evaluator")
graph.add_conditional_edges(
    "evaluator",
    should_replan,
    {"replan": "planner", "done": END},
)

agent = graph.compile()


if __name__ == "__main__":
    result = agent.invoke(
        {
            "goal": (
                "Design a rate-limiting strategy for an AI agent API "
                "in an enterprise platform that serves thousands of internal users."
            ),
            "plan": "",
            "result": "",
            "evaluation": "",
            "score": 0,
            "attempts": 0,
        }
    )

    print(f"Completed in {result['attempts']} attempt(s) | Score: {result['score']}/5")
    print(f"\nFinal Plan:\n{result['plan']}")
    print(f"\nFinal Result:\n{result['result']}")
    print(f"\nEvaluator Feedback: {result['evaluation']}")
