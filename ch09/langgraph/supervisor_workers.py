"""
Chapter 9 — Multi-Agent Systems

LangGraph example: supervisor and worker agents.

The supervisor inspects shared state, decides which specialist should act next,
and loops until the work is complete or a safety cap is reached. This pattern
is useful when different subtasks benefit from different prompts or specialist
roles, but a central coordinator still owns overall progress.
"""

import os
from typing import Literal

from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


MAX_ITERATIONS = 5


class SupervisorState(TypedDict):
    task: str
    worker_outputs: dict[str, str]
    supervisor_decision: str
    final_report: str
    iteration: int


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)


def supervisor(state: SupervisorState) -> dict[str, str | int]:
    outputs = state["worker_outputs"]
    if state["iteration"] >= MAX_ITERATIONS:
        return {"supervisor_decision": "done", "final_report": "Stopped due to MAX_ITERATIONS safety guard."}
    if "research" not in outputs:
        decision = "research"
    elif "analysis" not in outputs:
        decision = "analysis"
    elif "writing" not in outputs:
        decision = "writing"
    else:
        decision = "done"

    final_report = outputs.get("writing", "")
    print(f"[supervisor] iteration={state['iteration']} decision={decision}")
    return {
        "supervisor_decision": decision,
        "final_report": final_report,
        "iteration": state["iteration"] + 1,
    }


def route_from_supervisor(state: SupervisorState) -> Literal["research_worker", "analysis_worker", "writing_worker", "__end__"]:
    decision = state["supervisor_decision"]
    if decision == "research":
        return "research_worker"
    if decision == "analysis":
        return "analysis_worker"
    if decision == "writing":
        return "writing_worker"
    return "__end__"


def research_worker(state: SupervisorState) -> dict[str, dict[str, str]]:
    prompt = f"""
    Research the major risk factors for this task.
    Focus on safety, compliance, deployment, and oversight.

    Task:
    {state["task"]}
    """.strip()
    output = llm.invoke(prompt).content
    print("[research_worker] completed.")
    return {"worker_outputs": {**state["worker_outputs"], "research": output}}


def analysis_worker(state: SupervisorState) -> dict[str, dict[str, str]]:
    prompt = f"""
    Analyze the research findings and produce a risk assessment.
    Include likelihood, impact, and mitigation themes.

    Task:
    {state["task"]}

    Research:
    {state["worker_outputs"].get("research", "")}
    """.strip()
    output = llm.invoke(prompt).content
    print("[analysis_worker] completed.")
    return {"worker_outputs": {**state["worker_outputs"], "analysis": output}}


def writing_worker(state: SupervisorState) -> dict[str, dict[str, str] | str]:
    prompt = f"""
    Write a concise executive-ready risk assessment report.

    Task:
    {state["task"]}

    Research:
    {state["worker_outputs"].get("research", "")}

    Analysis:
    {state["worker_outputs"].get("analysis", "")}
    """.strip()
    output = llm.invoke(prompt).content
    print("[writing_worker] completed.")
    return {
        "worker_outputs": {**state["worker_outputs"], "writing": output},
        "final_report": output,
    }


graph = StateGraph(SupervisorState)
graph.add_node("supervisor", supervisor)
graph.add_node("research_worker", research_worker)
graph.add_node("analysis_worker", analysis_worker)
graph.add_node("writing_worker", writing_worker)

graph.add_edge(START, "supervisor")
graph.add_conditional_edges("supervisor", route_from_supervisor)
graph.add_edge("research_worker", "supervisor")
graph.add_edge("analysis_worker", "supervisor")
graph.add_edge("writing_worker", "supervisor")

supervisor_graph = graph.compile()


if __name__ == "__main__":
    result = supervisor_graph.invoke(
        {
            "task": "Produce a risk assessment report for deploying AI agents in a healthcare system",
            "worker_outputs": {},
            "supervisor_decision": "",
            "final_report": "",
            "iteration": 0,
        }
    )
    print("\n=== Final Report ===")
    print(result["final_report"])

