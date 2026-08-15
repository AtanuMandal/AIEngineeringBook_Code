"""
Chapter 17 — Multi-Agent Runtime and Enterprise Orchestration

LangGraph-aligned utility example: persistent runtime state for replay-safe agent execution.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class RuntimeTask:
    tenant_id: str
    workflow: str
    payload: dict[str, str]
    dedupe_key: str


class PersistentAgentRuntime:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _initialize(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS runtime_events (
                    event_id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    workflow TEXT NOT NULL,
                    dedupe_key TEXT NOT NULL,
                    status TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_runtime_dedupe ON runtime_events(tenant_id, dedupe_key)"
            )

    def run(self, task: RuntimeTask) -> dict[str, str]:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT result_json FROM runtime_events WHERE tenant_id = ? AND dedupe_key = ?",
                (task.tenant_id, task.dedupe_key),
            ).fetchone()
            if row:
                result = json.loads(row[0])
                result["idempotency"] = "replayed"
                return result

            session_id = f"s-{uuid.uuid4()}"
            result = {
                "status": "accepted",
                "execution_mode": "dry-run-safe",
                "session_id": session_id,
                "workflow": task.workflow,
                "summary": (
                    f"Prepared enterprise workflow '{task.workflow}' for tenant '{task.tenant_id}'. "
                    "Replace task planner with live tools in production."
                ),
            }
            conn.execute(
                """
                INSERT INTO runtime_events (
                    event_id, tenant_id, session_id, workflow, dedupe_key, status, payload_json, result_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"evt-{uuid.uuid4()}",
                    task.tenant_id,
                    session_id,
                    task.workflow,
                    task.dedupe_key,
                    "completed",
                    json.dumps(task.payload),
                    json.dumps(result),
                    utc_now(),
                ),
            )
            return result

    def recent_sessions(self, tenant_id: str, limit: int = 5) -> list[dict[str, str]]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT session_id, workflow, status, created_at
                FROM runtime_events
                WHERE tenant_id = ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (tenant_id, limit),
            ).fetchall()
        return [
            {"session_id": row[0], "workflow": row[1], "status": row[2], "created_at": row[3]}
            for row in rows
        ]


if __name__ == "__main__":
    runtime = PersistentAgentRuntime(Path(__file__).with_name("runtime_state.db"))
    command = RuntimeTask(
        tenant_id="contoso-finance",
        workflow="invoice-reconciliation",
        payload={"batch_id": "b-1024", "risk_band": "medium"},
        dedupe_key="contoso-finance:b-1024",
    )

    first = runtime.run(command)
    second = runtime.run(command)

    print("First run :", json.dumps(first, indent=2))
    print("Replay    :", json.dumps(second, indent=2))
    print("Sessions  :", json.dumps(runtime.recent_sessions("contoso-finance"), indent=2))
