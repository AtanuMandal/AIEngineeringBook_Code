import os
from typing_extensions import TypedDict

from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph


class AgentState(TypedDict):
    user_request: str
    plan: str
    answer: str


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)


def create_plan(state: AgentState) -> dict[str, str]:
    prompt = f"""
    You are an enterprise AI planner.
    Create a short action plan for the user's request.
    Return plain text with 2 or 3 concise bullet points.

    Request:
    {state["user_request"]}
    """.strip()
    return {"plan": llm.invoke(prompt).content}


def create_answer(state: AgentState) -> dict[str, str]:
    prompt = f"""
    You are a helpful enterprise AI assistant.
    Use the plan below to answer the user in a practical, direct style.

    Plan:
    {state["plan"]}

    User request:
    {state["user_request"]}
    """.strip()
    return {"answer": llm.invoke(prompt).content}


graph = StateGraph(AgentState)
graph.add_node("create_plan", create_plan)
graph.add_node("create_answer", create_answer)
graph.add_edge(START, "create_plan")
graph.add_edge("create_plan", "create_answer")
graph.add_edge("create_answer", END)

agent = graph.compile()


if __name__ == "__main__":
    result = agent.invoke(
        {
            "user_request": "Explain why enterprises should use constrained agents instead of fully autonomous agents.",
            "plan": "",
            "answer": "",
        }
    )
    print("Plan:\n", result["plan"])
    print("\nAnswer:\n", result["answer"])
