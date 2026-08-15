"""
Chapter 7 — Tool Calling and External Integrations

LangChain example: tool calling with middleware-style interception.

This sample wraps three tools with a small middleware layer that performs
three governance tasks before the underlying tool runs:
1. Input validation against a Pydantic schema.
2. Audit logging with timestamps and normalized arguments.
3. Usage counting so operators can watch for rate-limit pressure.

The wrapped tools are then passed into a ReAct agent created with
`create_react_agent`, showing that tool governance can be added without
changing the core agent loop.
"""

import os
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field


llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0,
)

KNOWLEDGE_BASE = {
    "retries": "Use bounded retries with jitter and a final fallback path for all external tools.",
    "mcp": "Model Context Protocol standardizes how tools, prompts, and resources are exposed to models.",
    "security": "High-risk tool actions should be validated, logged, and optionally routed through human approval.",
}
WEATHER_DATA = {
    "seattle": {"temperature_c": 14, "conditions": "Light rain", "risk": "Low"},
    "london": {"temperature_c": 11, "conditions": "Cloudy", "risk": "Low"},
    "mumbai": {"temperature_c": 31, "conditions": "Humid", "risk": "Moderate"},
}


class KnowledgeBaseInput(BaseModel):
    query: str = Field(..., min_length=3, description="Topic to search in the knowledge base.")


class WeatherInput(BaseModel):
    city: str = Field(..., min_length=2, description="City name.")


class NotificationInput(BaseModel):
    recipient: str = Field(..., min_length=3, description="Notification target.")
    message: str = Field(..., min_length=5, description="Message body.")


class ToolMiddleware:
    """Simple middleware that validates, logs, and counts tool usage."""

    def __init__(self) -> None:
        self.call_counts: dict[str, int] = defaultdict(int)
        self.audit_log: list[dict[str, Any]] = []

    def invoke(self, tool_name: str, schema: type[BaseModel], handler, **kwargs: Any) -> Any:
        validated = schema.model_validate(kwargs)
        timestamp = datetime.now(timezone.utc).isoformat()
        self.call_counts[tool_name] += 1

        entry = {
            "timestamp": timestamp,
            "tool": tool_name,
            "args": validated.model_dump(),
            "count": self.call_counts[tool_name],
        }
        self.audit_log.append(entry)
        print(f"[middleware] {timestamp} -> {tool_name} {validated.model_dump()} (count={self.call_counts[tool_name]})")

        result = handler(**validated.model_dump())
        if self.call_counts[tool_name] >= 3:
            print(f"[middleware] Rate-limit awareness: '{tool_name}' has been used {self.call_counts[tool_name]} times.")
        return result


middleware = ToolMiddleware()
sent_notifications: list[dict[str, str]] = []


def _search_knowledge_base(query: str) -> str:
    lowered = query.lower()
    matches = [f"{key}: {value}" for key, value in KNOWLEDGE_BASE.items() if key in lowered]
    return "\n".join(matches) if matches else "No direct match found. Try security, retries, or MCP."


def _get_weather_data(city: str) -> str:
    weather = WEATHER_DATA.get(city.lower())
    if weather is None:
        return f"No weather snapshot is available for {city}."
    return f"{city.title()}: {weather['temperature_c']}°C, {weather['conditions']}, operational risk {weather['risk']}."


def _send_notification(recipient: str, message: str) -> str:
    sent_notifications.append({"recipient": recipient, "message": message})
    return f"Notification queued for {recipient}: {message}"


@tool
def search_knowledge_base(query: str) -> str:
    """Search a small enterprise knowledge base for architecture or policy guidance."""
    return middleware.invoke("search_knowledge_base", KnowledgeBaseInput, _search_knowledge_base, query=query)


@tool
def get_weather_data(city: str) -> str:
    """Retrieve mock weather data that might influence operational decisions."""
    return middleware.invoke("get_weather_data", WeatherInput, _get_weather_data, city=city)


@tool
def send_notification(recipient: str, message: str) -> str:
    """Send a notification after the agent completes a tool-driven workflow."""
    return middleware.invoke(
        "send_notification",
        NotificationInput,
        _send_notification,
        recipient=recipient,
        message=message,
    )


agent = create_react_agent(
    llm,
    tools=[search_knowledge_base, get_weather_data, send_notification],
    prompt=(
        "You are a governance-aware tool-calling assistant. "
        "Use tools when factual lookup or operational actions are needed. "
        "Prefer grounded, audit-friendly answers."
    ),
)


if __name__ == "__main__":
    example_queries = [
        "Search the knowledge base for guidance on retries, then notify the platform team with a short recommendation.",
        "What is the weather in Seattle today, and should I notify facilities if the operational risk is not low?",
    ]

    for query in example_queries:
        print(f"\nUser: {query}")
        result = agent.invoke({"messages": [("user", query)]})
        print("Agent:", result["messages"][-1].content)

    print("\nUsage counts:", dict(middleware.call_counts))
    print("Notifications sent:", sent_notifications)

