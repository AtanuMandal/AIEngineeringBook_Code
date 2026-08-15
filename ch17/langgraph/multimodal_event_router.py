"""
Chapter 17 — Multi-Agent Runtime and Enterprise Orchestration

LangGraph-aligned utility example: multimodal event routing with enterprise-safe defaults.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

EventType = Literal["text", "image", "audio"]


@dataclass(frozen=True)
class Event:
    event_id: str
    tenant_id: str
    event_type: EventType
    content: str
    sensitivity: Literal["low", "medium", "high"]


def classify_lane(event: Event) -> str:
    if event.sensitivity == "high":
        return "human-review"
    if event.event_type == "image":
        return "vision-analysis"
    if event.event_type == "audio":
        return "speech-triage"
    return "text-operations"


def route_event(event: Event) -> dict[str, str]:
    lane = classify_lane(event)
    action = {
        "human-review": "Queue event for analyst approval before agent response.",
        "vision-analysis": "Run OCR + policy checks before retrieval.",
        "speech-triage": "Run transcription and classify escalation urgency.",
        "text-operations": "Run retrieval-augmented response with compliance filters.",
    }[lane]
    return {
        "event_id": event.event_id,
        "tenant_id": event.tenant_id,
        "lane": lane,
        "action": action,
        "mode": "dry-run-safe",
    }


def load_sample_events(path: Path) -> list[Event]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [Event(**item) for item in data]


if __name__ == "__main__":
    event_file = Path(__file__).with_name("sample_events.json")
    events = load_sample_events(event_file)
    for event in events:
        decision = route_event(event)
        print(json.dumps(decision, indent=2))
