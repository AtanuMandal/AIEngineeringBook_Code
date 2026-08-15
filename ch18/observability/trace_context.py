from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4


@dataclass(frozen=True)
class TraceContext:
    trace_id: str
    tenant_id: str
    user_id: str
    started_at_utc: str


def new_trace_context(tenant_id: str, user_id: str) -> TraceContext:
    return TraceContext(
        trace_id=f"trace-{uuid4()}",
        tenant_id=tenant_id,
        user_id=user_id,
        started_at_utc=datetime.now(timezone.utc).isoformat(),
    )
