"""
Chapter 4 — Prompt Engineering Fundamentals

LangGraph example: zero-shot, few-shot, and chain-of-thought patterns run
side-by-side on the same engineering question so readers can compare outputs.

Each pattern is a discrete node in the graph, making the prompt construction
explicit and easy to experiment with.
"""

import os
from typing_extensions import TypedDict

from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)

FEW_SHOT_EXAMPLES = """
Q: Should we use a large model or a small model for a classification task?
A: Use a small model. Classification is well-scoped and cheap to run at scale.

Q: Should we cache LLM responses in a high-traffic API?
A: Yes, for deterministic queries. Caching cuts latency and token cost significantly.
""".strip()


class PromptState(TypedDict):
    question: str
    zero_shot: str
    few_shot: str
    chain_of_thought: str


def zero_shot_node(state: PromptState) -> dict:
    """Direct question with no examples or reasoning guidance."""
    prompt = f"Answer this engineering question concisely:\n\n{state['question']}"
    return {"zero_shot": llm.invoke(prompt).content}


def few_shot_node(state: PromptState) -> dict:
    """Question with examples that anchor the response style and length."""
    prompt = f"""Answer in the same concise style as the examples below.

{FEW_SHOT_EXAMPLES}

Q: {state['question']}
A:""".strip()
    return {"few_shot": llm.invoke(prompt).content}


def chain_of_thought_node(state: PromptState) -> dict:
    """Step-by-step reasoning before committing to a final answer."""
    prompt = f"""Think through the question step by step, then give a final recommendation.

Question: {state['question']}

Step-by-step reasoning:""".strip()
    return {"chain_of_thought": llm.invoke(prompt).content}


graph = StateGraph(PromptState)
graph.add_node("zero_shot", zero_shot_node)
graph.add_node("few_shot", few_shot_node)
graph.add_node("chain_of_thought", chain_of_thought_node)

# Run all three patterns in sequence on the same question.
graph.add_edge(START, "zero_shot")
graph.add_edge("zero_shot", "few_shot")
graph.add_edge("few_shot", "chain_of_thought")
graph.add_edge("chain_of_thought", END)

agent = graph.compile()


if __name__ == "__main__":
    result = agent.invoke(
        {
            "question": (
                "When should an enterprise team prefer fine-tuning a model "
                "over improving the prompt?"
            ),
            "zero_shot": "",
            "few_shot": "",
            "chain_of_thought": "",
        }
    )

    print("=== Zero-Shot ===")
    print(result["zero_shot"])

    print("\n=== Few-Shot ===")
    print(result["few_shot"])

    print("\n=== Chain-of-Thought ===")
    print(result["chain_of_thought"])
