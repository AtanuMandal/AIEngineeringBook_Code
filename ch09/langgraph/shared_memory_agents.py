"""
Chapter 9 — Multi-Agent Systems

LangGraph example: specialists coordinating through shared memory.

DataAgent gathers system facts and stores them in a shared context dictionary.
PolicyAgent then reads that same context and evaluates compliance implications.
The coordinator routes work until the task is complete, demonstrating how
multi-agent systems can accumulate context without passing long free-form text
between every step.
"""

import os
from typing import Literal

from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict


class SharedMemoryState(TypedDict):
    shared_context: dict[str, str]
    agent_messages: list[str]
    current_agent: str
    task_complete: bool


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)


def coordinator(state: SharedMemoryState) -> dict[str, str | bool]:
    context = state["shared_context"]
    if "data_assessment" not in context:
        next_agent = "DataAgent"
    elif "policy_assessment" not in context:
        next_agent = "PolicyAgent"
    else:
        next_agent = "done"

    print(f"[coordinator] routing to {next_agent}")
    return {"current_agent": next_agent, "task_complete": next_agent == "done"}


def route_next(state: SharedMemoryState) -> Literal["data_agent", "policy_agent", "__end__"]:
    if state["task_complete"]:
        return "__end__"
    return "data_agent" if state["current_agent"] == "DataAgent" else "policy_agent"


def data_agent(state: SharedMemoryState) -> dict[str, dict[str, str] | list[str]]:
    task = state["shared_context"]["task"]
    prompt = f"""
    You are DataAgent. Assess the data architecture implications of this task.
    Be concrete about PII sensitivity, storage scope, retrieval needs, and risk.

    Task:
    {task}
    """.strip()
    assessment = llm.invoke(prompt).content
    updated_context = dict(state["shared_context"])
    updated_context["data_assessment"] = assessment

    messages = [*state["agent_messages"], f"DataAgent stored data_assessment: {assessment[:120]}..."]
    print("[DataAgent] shared context updated.")
    return {"shared_context": updated_context, "agent_messages": messages}


def policy_agent(state: SharedMemoryState) -> dict[str, dict[str, str] | list[str]]:
    task = state["shared_context"]["task"]
    data_assessment = state["shared_context"]["data_assessment"]
    prompt = f"""
    You are PolicyAgent. Review whether the following plan complies with privacy
    and enterprise policy requirements. Explicitly read the DataAgent context.

    Task:
    {task}

    DataAgent context:
    {data_assessment}
    """.strip()
    assessment = llm.invoke(prompt).content
    updated_context = dict(state["shared_context"])
    updated_context["policy_assessment"] = assessment

    messages = [*state["agent_messages"], f"PolicyAgent read data_assessment and stored policy_assessment: {assessment[:120]}..."]
    print("[PolicyAgent] reused shared context from DataAgent.")
    return {"shared_context": updated_context, "agent_messages": messages}


graph = StateGraph(SharedMemoryState)
graph.add_node("coordinator", coordinator)
graph.add_node("data_agent", data_agent)
graph.add_node("policy_agent", policy_agent)

graph.add_edge(START, "coordinator")
graph.add_conditional_edges("coordinator", route_next)
graph.add_edge("data_agent", "coordinator")
graph.add_edge("policy_agent", "coordinator")

shared_memory_graph = graph.compile()


if __name__ == "__main__":
    result = shared_memory_graph.invoke(
        {
            "shared_context": {
                "task": "Check if we can store customer PII in our new AI system's vector database"
            },
            "agent_messages": [],
            "current_agent": "",
            "task_complete": False,
        }
    )
    print("\n=== Shared Context ===")
    for key, value in result["shared_context"].items():
        print(f"{key}: {value}\n")

