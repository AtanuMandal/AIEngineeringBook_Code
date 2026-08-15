"""
Chapter 5 — Architecture of Agentic Systems

LangGraph example: human-in-the-loop using interrupt_before.

The graph pauses before the execute_action node so a human can review
the proposed action and approve or cancel it. This pattern is essential
for any agent that takes irreversible or high-risk actions.

Flow:
  plan_action  →  [INTERRUPT — human review]  →  execute_action  →  END
"""

import os
from typing_extensions import TypedDict

from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)


class ApprovalState(TypedDict):
    user_request: str
    proposed_action: str
    approved: bool
    outcome: str


def plan_action(state: ApprovalState) -> dict:
    """Generate a specific, concrete action proposal from the user's request."""
    prompt = f"""You are an enterprise automation agent.
Describe the single most impactful action to fulfil this request.
Be specific — name the system, resource, or service involved.
Write one short paragraph only.

Request: {state['user_request']}""".strip()

    return {"proposed_action": llm.invoke(prompt).content}


def execute_action(state: ApprovalState) -> dict:
    """Execute the action only if approved by the human reviewer."""
    if not state.get("approved", False):
        return {"outcome": "Action was cancelled by the human reviewer. No changes made."}

    prompt = f"""Simulate executing this action and describe the outcome in one sentence.

Action: {state['proposed_action']}""".strip()

    return {"outcome": llm.invoke(prompt).content}


graph = StateGraph(ApprovalState)
graph.add_node("plan_action", plan_action)
graph.add_node("execute_action", execute_action)

graph.add_edge(START, "plan_action")
graph.add_edge("plan_action", "execute_action")
graph.add_edge("execute_action", END)

# interrupt_before pauses the graph just before execute_action.
# The graph state is persisted by the checkpointer so it can be resumed later.
checkpointer = MemorySaver()
agent = graph.compile(checkpointer=checkpointer, interrupt_before=["execute_action"])


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "approval-demo-1"}}

    # Phase 1: run until the interrupt — the graph stops before execute_action.
    partial_state = agent.invoke(
        {
            "user_request": (
                "Scale down the staging Kubernetes cluster to zero replicas overnight to save costs."
            ),
            "proposed_action": "",
            "approved": False,
            "outcome": "",
        },
        config,
    )

    print("=== Proposed Action (awaiting human approval) ===")
    print(partial_state["proposed_action"])

    # Human review — in production this would be a UI, Slack message, or approval ticket.
    decision = input("\nApprove this action? (yes/no): ").strip().lower()
    approved = decision == "yes"

    # Phase 2: update state with the human's decision, then resume execution.
    agent.update_state(config, {"approved": approved})
    final_state = agent.invoke(None, config)

    print("\n=== Outcome ===")
    print(final_state["outcome"])
