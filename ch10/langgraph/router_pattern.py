"""
Chapter 10 — AI System Design Patterns

LangGraph example: intent routing without a large if/else block.

An intent-classifier node produces structured output, and graph edges route to
the appropriate handler. This keeps routing logic declarative and easy to
extend as new intents or handlers are added.
"""

import os
from typing import Literal

from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel
from typing_extensions import TypedDict


class RouterState(TypedDict):
    user_input: str
    intent: str
    routed_to: str
    response: str


class IntentDecision(BaseModel):
    intent: Literal["faq", "support_ticket", "account_query", "general_chat"]


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)
classifier = llm.with_structured_output(IntentDecision)


def intent_classifier(state: RouterState) -> dict[str, str]:
    decision = classifier.invoke(
        f"Classify the user request into one of faq, support_ticket, account_query, general_chat:\n{state['user_input']}"
    )
    return {"intent": decision.intent}


def route_intent(state: RouterState) -> Literal["faq_handler", "support_handler", "account_handler", "general_handler"]:
    mapping = {
        "faq": "faq_handler",
        "support_ticket": "support_handler",
        "account_query": "account_handler",
        "general_chat": "general_handler",
    }
    return mapping[state["intent"]]


def faq_handler(state: RouterState) -> dict[str, str]:
    return {"routed_to": "FAQService", "response": "This looks like a product FAQ. Here is the relevant help-center answer."}


def support_handler(state: RouterState) -> dict[str, str]:
    return {"routed_to": "SupportDesk", "response": "I routed this to support-ticket handling and would create a case with troubleshooting details."}


def account_handler(state: RouterState) -> dict[str, str]:
    return {"routed_to": "AccountOps", "response": "This is an account query. I would verify identity, inspect the account record, and respond with account-specific details."}


def general_handler(state: RouterState) -> dict[str, str]:
    return {"routed_to": "GeneralAssistant", "response": "This is general conversation, so I would answer directly without using a domain-specific workflow."}


graph = StateGraph(RouterState)
graph.add_node("intent_classifier", intent_classifier)
graph.add_node("faq_handler", faq_handler)
graph.add_node("support_handler", support_handler)
graph.add_node("account_handler", account_handler)
graph.add_node("general_handler", general_handler)

graph.add_edge(START, "intent_classifier")
graph.add_conditional_edges("intent_classifier", route_intent)
graph.add_edge("faq_handler", END)
graph.add_edge("support_handler", END)
graph.add_edge("account_handler", END)
graph.add_edge("general_handler", END)

router_graph = graph.compile()


if __name__ == "__main__":
    examples = [
        "How do I reset my password?",
        "My last invoice is wrong and I need a support ticket.",
        "Can you tell me why my account is suspended?",
        "What do you think about agentic AI trends?",
    ]
    for user_input in examples:
        result = router_graph.invoke({"user_input": user_input, "intent": "", "routed_to": "", "response": ""})
        print(f"\nInput   : {user_input}")
        print(f"Intent  : {result['intent']}")
        print(f"Routed  : {result['routed_to']}")
        print(f"Response: {result['response']}")

