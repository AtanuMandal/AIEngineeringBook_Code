"""
Chapter 15 — Fine-Tuning and Enterprise Adaptation

LangGraph example: route requests to base model or domain adapter using
task risk and domain-specificity.
"""

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class DecisionState(TypedDict):
    user_request: str
    domain_specificity: Literal["low", "medium", "high"]
    risk_level: Literal["low", "medium", "high"]
    route: Literal["base_model", "domain_adapter"]
    reason: str
    response: str


def assess_request(state: DecisionState) -> dict[str, str]:
    text = state["user_request"].lower()
    score = len(text.split())
    if any(term in text for term in ["sox", "hipaa", "sop", "policy", "regulatory", "contract"]):
        score += 15
    if score < 12:
        domain = "low"
    elif score < 22:
        domain = "medium"
    else:
        domain = "high"

    if any(term in text for term in ["approve", "deny", "legal", "breach", "incident"]):
        risk = "high"
    elif "recommend" in text or "tradeoff" in text:
        risk = "medium"
    else:
        risk = "low"

    return {"domain_specificity": domain, "risk_level": risk}


def choose_route(state: DecisionState) -> dict[str, str]:
    domain = state["domain_specificity"]
    risk = state["risk_level"]
    if domain == "high" or risk == "high":
        return {
            "route": "domain_adapter",
            "reason": "High specificity/risk request should use adapted model plus stricter controls.",
        }
    return {"route": "base_model", "reason": "General request can use base model with policy wrapper."}


def invoke_base_model(state: DecisionState) -> dict[str, str]:
    """Execute the request using a general-purpose base model with a standard policy wrapper."""
    # In production: call your base LLM API here (e.g. OpenAI, Anthropic, Gemini)
    # response = llm_client.chat(model="gpt-4o", messages=[{"role": "user", "content": state["user_request"]}])
    response = f"[BASE MODEL] Responding to: '{state['user_request']}' — standard policy controls applied."
    return {"response": response}


def invoke_domain_adapter(state: DecisionState) -> dict[str, str]:
    """Execute the request using a fine-tuned domain adapter with stricter controls and audit logging."""
    # In production: call your fine-tuned/adapted model endpoint here
    # response = llm_client.chat(model="ft:gpt-4o:org:domain-adapter", messages=[{"role": "user", "content": state["user_request"]}])
    print(f"[AUDIT LOG] High-risk request routed to domain adapter — domain={state['domain_specificity']}, risk={state['risk_level']}")
    response = f"[DOMAIN ADAPTER] Responding to: '{state['user_request']}' — stricter controls and audit trail active."
    return {"response": response}


graph = StateGraph(DecisionState)
graph.add_node("assess_request", assess_request)
graph.add_node("choose_route", choose_route)
graph.add_node("invoke_base_model", invoke_base_model)
graph.add_node("invoke_domain_adapter", invoke_domain_adapter)
graph.add_edge(START, "assess_request")
graph.add_edge("assess_request", "choose_route")
graph.add_conditional_edges(
    "choose_route",
    lambda s: s["route"],
    {"base_model": "invoke_base_model", "domain_adapter": "invoke_domain_adapter"},
)
graph.add_edge("invoke_base_model", END)
graph.add_edge("invoke_domain_adapter", END)
decision_graph = graph.compile()


if __name__ == "__main__":
    prompts = [
        "Summarize our customer support FAQ in five bullets.",
        "Should we deny this SOX control exception request from finance?",
    ]
    for prompt in prompts:
        result = decision_graph.invoke(
            {
                "user_request": prompt,
                "domain_specificity": "low",
                "risk_level": "low",
                "route": "base_model",
                "reason": "",
            }
        )
        print(f"\nRequest: {prompt}")
        print(f"Domain specificity: {result['domain_specificity']}")
        print(f"Risk level: {result['risk_level']}")
        print(f"Route: {result['route']}")
        print(f"Reason: {result['reason']}")
        print(f"Response: {result['response']}")
