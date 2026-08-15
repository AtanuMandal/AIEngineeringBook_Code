import os
from typing import Literal

from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI


class RouteDecision(BaseModel):
    route: Literal["faq", "research"] = Field(
        description="Use faq for routine questions and research for open-ended analysis."
    )
    reason: str


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
).with_structured_output(RouteDecision)


def deterministic_router(user_request: str) -> str:
    if "password" in user_request.lower() or "reset" in user_request.lower():
        return "faq"
    return "research"


def agentic_router(user_request: str) -> RouteDecision:
    return llm.invoke(
        f"""
        Decide whether this request is a routine FAQ question or an open-ended research task.
        Return a structured response.

        Request:
        {user_request}
        """.strip()
    )


if __name__ == "__main__":
    request = "Compare the risks and benefits of giving a support agent access to billing tools."
    print("Deterministic route:", deterministic_router(request))
    decision = agentic_router(request)
    print("Agentic route:", decision.route)
    print("Reason:", decision.reason)
