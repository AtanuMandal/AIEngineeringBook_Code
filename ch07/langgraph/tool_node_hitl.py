"""
Chapter 7 — Tool Calling and External Integrations

LangGraph example: explicit ToolNode orchestration with human-in-the-loop review.

The graph lets the model decide when a tool is needed, but high-risk actions are
paused with `interrupt()` before the tool is allowed to run. Read-only database
queries execute immediately, while state-changing actions require a human resume
command. The write tool also carries a retry decorator so transient failures are
handled inside the tool boundary.
"""

import json
import os
from functools import wraps
from typing import Any, Literal

from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import Command, interrupt


def retry_tool(max_attempts: int = 3):
    """Retry a tool a fixed number of times before surfacing an error."""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_error: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:  # pragma: no cover - demonstration logic
                    last_error = exc
                    print(f"[retry] {func.__name__} attempt {attempt} failed: {exc}")
            raise RuntimeError(f"{func.__name__} failed after {max_attempts} attempts") from last_error

        return wrapper

    return decorator


class AgentState(MessagesState):
    tool_calls_pending: bool
    human_approved: bool


database = {
    "acct-1042": {"customer": "Northwind Finance", "status": "active", "risk_score": 2},
    "workspace-77": {"customer": "Apex Health", "status": "review_required", "risk_score": 4},
}
action_attempts = {"disable_workspace": 0}


@tool
def query_database(record_id: str) -> dict[str, Any]:
    """Query structured data from a mock enterprise database."""
    record = database.get(record_id.lower())
    if record is None:
        return {"record_id": record_id, "status": "not_found"}
    return {"record_id": record_id, **record}


@tool
@retry_tool(max_attempts=3)
def execute_action(action: str, target: str) -> str:
    """Execute a state-changing administrative action after approval."""
    if action.lower() == "disable_workspace":
        action_attempts["disable_workspace"] += 1
        if action_attempts["disable_workspace"] < 2:
            raise RuntimeError("Transient control plane timeout.")
    return f"Executed action '{action}' on '{target}'. Audit entry recorded."


tools = [query_database, execute_action]
tool_node = ToolNode(tools)
llm = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), temperature=0).bind_tools(tools)


def llm_node(state: AgentState) -> dict[str, Any]:
    response = llm.invoke(state["messages"])
    return {"messages": [response], "tool_calls_pending": bool(getattr(response, "tool_calls", []))}


def should_use_tool(state: AgentState) -> Literal["tool_node", "human_review", "__end__"]:
    last_message = state["messages"][-1]
    if not getattr(last_message, "tool_calls", []):
        return "__end__"
    tool_name = last_message.tool_calls[0]["name"]
    return "human_review" if tool_name == "execute_action" else "tool_node"


def human_review(state: AgentState) -> dict[str, Any]:
    last_message = state["messages"][-1]
    pending_call = last_message.tool_calls[0]
    approval = interrupt(
        {
            "question": "Approve this action?",
            "tool_name": pending_call["name"],
            "arguments": pending_call["args"],
            "reason": "State-changing operations require a human checkpoint.",
        }
    )
    approved = bool(approval.get("approved", False))
    if not approved:
        return {
            "human_approved": False,
            "tool_calls_pending": False,
            "messages": [AIMessage(content="Human reviewer denied the requested action. No change was made.")],
        }
    return {"human_approved": True, "tool_calls_pending": True}


def continue_or_end(state: AgentState) -> Literal["tool_node", "__end__"]:
    return "tool_node" if state.get("human_approved", False) else "__end__"


graph = StateGraph(AgentState)
graph.add_node("llm_node", llm_node)
graph.add_node("tool_node", tool_node)
graph.add_node("human_review", human_review)

graph.add_edge(START, "llm_node")
graph.add_conditional_edges("llm_node", should_use_tool)
graph.add_conditional_edges("human_review", continue_or_end)
graph.add_edge("tool_node", "llm_node")

agent = graph.compile()


if __name__ == "__main__":
    print("=== Read-only tool call ===")
    read_result = agent.invoke(
        {
            "messages": [("user", "Query database record acct-1042 and summarize the risk profile.")],
            "tool_calls_pending": False,
            "human_approved": False,
        }
    )
    print(read_result["messages"][-1].content)

    print("\n=== Action requiring human approval ===")
    config = {"configurable": {"thread_id": "chapter-7-hitl-demo"}}
    action_input = {
        "messages": [("user", "Execute action disable_workspace for target workspace-77.")],
        "tool_calls_pending": False,
        "human_approved": False,
    }
    first_pass = agent.invoke(action_input, config=config)
    print("Graph paused for review:")
    print(json.dumps(first_pass["__interrupt__"][0].value, indent=2))

    resumed = agent.invoke(Command(resume={"approved": True}), config=config)
    print("\nResumed after approval:")
    print(resumed["messages"][-1].content)

