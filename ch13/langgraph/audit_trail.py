"""
Chapter 13 — Security, Governance, and Compliance

LangGraph-aligned utility example: append-only audit trail with trace context.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class TraceContext:
    run_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    parent_run_id: str | None = None
    agent_id: str = ""
    user_id: str = ""
    session_id: str = ""
    config_version: str = "ch13-v1"
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def child_context(self, child_agent_id: str) -> "TraceContext":
        return TraceContext(
            parent_run_id=self.run_id,
            agent_id=child_agent_id,
            user_id=self.user_id,
            session_id=self.session_id,
            config_version=self.config_version,
        )


class AuditTrail:
    def __init__(self, file_path: Path) -> None:
        self.file_path = file_path
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def append_event(self, trace: TraceContext, event_type: str, details: dict[str, str]) -> None:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_id": str(uuid.uuid4()),
            "event_type": event_type,
            "trace": {
                **asdict(trace),
                "started_at": trace.started_at.isoformat(),
            },
            "details": details,
        }
        with self.file_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")

    def query_by_user(self, user_id: str) -> list[dict]:
        if not self.file_path.exists():
            return []
        matches: list[dict] = []
        with self.file_path.open("r", encoding="utf-8") as handle:
            for line in handle:
                record = json.loads(line)
                if record["trace"]["user_id"] == user_id:
                    matches.append(record)
        return matches


if __name__ == "__main__":
    audit_file = Path(__file__).with_name("audit_events.jsonl")
    audit = AuditTrail(audit_file)

    root = TraceContext(agent_id="orchestrator", user_id="u-2048", session_id="s-9001")
    child = root.child_context("retrieval-agent")

    audit.append_event(root, "user_prompt_received", {"prompt_hash": "sha256:8ab1..."})
    audit.append_event(child, "tool_call_executed", {"tool_name": "search_docs", "status": "success"})
    audit.append_event(root, "response_emitted", {"policy_checks": "input,output,tool-gate"})

    user_events = audit.query_by_user("u-2048")
    print(f"Audit file : {audit_file}")
    print(f"User events: {len(user_events)}")
    if user_events:
        print("Last event :", user_events[-1]["event_type"], "run_id=", user_events[-1]["trace"]["run_id"])
