"""
Chapter 8 — Planning, Reasoning, and Reflection

LangGraph example: multi-step task decomposition and execution.

The graph first breaks a strategic objective into a small plan, then executes
each subtask in sequence, and finally aggregates the partial results into a
single recommendation. This pattern is useful when a task is too broad for a
single prompt and benefits from explicit, inspectable intermediate state.
"""

import os
from typing import Literal

from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class DecompositionState(TypedDict):
    objective: str
    subtasks: list[str]
    completed_tasks: list[str]
    results: dict[str, str]
    current_task_index: int


class SubtaskPlan(BaseModel):
    subtasks: list[str] = Field(..., min_length=3, description="A short ordered plan of 3-5 subtasks.")


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)
planner_llm = llm.with_structured_output(SubtaskPlan)


def decomposer(state: DecompositionState) -> dict[str, list[str] | int]:
    prompt = f"""
    Decompose the following enterprise objective into 3 to 5 sequential subtasks.
    Make the tasks practical, specific, and suitable for a regulated environment.

    Objective:
    {state["objective"]}
    """.strip()
    plan = planner_llm.invoke(prompt)
    print("[decomposer] Planned subtasks:")
    for idx, task in enumerate(plan.subtasks, start=1):
        print(f"  {idx}. {task}")
    return {"subtasks": plan.subtasks, "current_task_index": 0}


def executor(state: DecompositionState) -> dict[str, list[str] | dict[str, str] | int]:
    subtask = state["subtasks"][state["current_task_index"]]
    prompt = f"""
    Execute this planning subtask for the objective below.
    Return a concise but concrete result with risks, assumptions, and recommendations.

    Objective:
    {state["objective"]}

    Subtask:
    {subtask}
    """.strip()
    result = llm.invoke(prompt).content

    updated_completed = [*state["completed_tasks"], subtask]
    updated_results = dict(state["results"])
    updated_results[subtask] = result

    print(f"[executor] Completed task {state['current_task_index'] + 1}: {subtask}")
    return {
        "completed_tasks": updated_completed,
        "results": updated_results,
        "current_task_index": state["current_task_index"] + 1,
    }


def more_tasks(state: DecompositionState) -> Literal["executor", "aggregator"]:
    return "executor" if state["current_task_index"] < len(state["subtasks"]) else "aggregator"


def aggregator(state: DecompositionState) -> dict[str, dict[str, str]]:
    synthesis_prompt = f"""
    Combine the subtask outputs into a feasibility assessment.
    Produce a structured recommendation with:
    - deployment viability
    - main regulatory blockers
    - mitigating controls
    - next steps

    Objective:
    {state["objective"]}

    Results:
    {state["results"]}
    """.strip()
    final_report = llm.invoke(synthesis_prompt).content
    aggregated = dict(state["results"])
    aggregated["final_report"] = final_report
    print("[aggregator] Final report assembled.")
    return {"results": aggregated}


graph = StateGraph(DecompositionState)
graph.add_node("decomposer", decomposer)
graph.add_node("executor", executor)
graph.add_node("aggregator", aggregator)

graph.add_edge(START, "decomposer")
graph.add_edge("decomposer", "executor")
graph.add_conditional_edges("executor", more_tasks)
graph.add_edge("aggregator", END)

task_graph = graph.compile()


if __name__ == "__main__":
    result = task_graph.invoke(
        {
            "objective": "Analyze the feasibility of deploying a multi-agent AI system in a regulated financial services environment",
            "subtasks": [],
            "completed_tasks": [],
            "results": {},
            "current_task_index": 0,
        }
    )
    print("\n=== Final Feasibility Report ===")
    print(result["results"]["final_report"])

