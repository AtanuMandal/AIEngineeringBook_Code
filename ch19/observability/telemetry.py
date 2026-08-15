from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass


@dataclass(frozen=True)
class TelemetryContext:
    trace_id: str
    tenant_id: str
    request_id: str


def build_telemetry(service_name: str = "chapter19-research-agent") -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s trace_id=%(trace_id)s tenant=%(tenant_id)s %(message)s",
    )
    logger = logging.getLogger(service_name)
    return logging.LoggerAdapter(logger, {"trace_id": "-", "tenant_id": "-"})  # type: ignore[return-value]


def new_context(tenant_id: str, request_id: str) -> TelemetryContext:
    return TelemetryContext(trace_id=str(uuid.uuid4()), tenant_id=tenant_id, request_id=request_id)
