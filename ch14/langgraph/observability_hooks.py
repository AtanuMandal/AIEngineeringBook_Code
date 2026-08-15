from __future__ import annotations

import logging
import os
import time
import uuid
from contextlib import contextmanager
from typing import Iterator

try:
    from opentelemetry import trace
except ImportError:  # pragma: no cover - optional dependency
    trace = None


def configure_observability(service_name: str) -> logging.Logger:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s request_id=%(request_id)s %(message)s",
    )
    base_logger = logging.getLogger(service_name)
    return logging.LoggerAdapter(base_logger, {"request_id": "-"})  # type: ignore[return-value]


@contextmanager
def request_scope(logger: logging.Logger, request_id: str | None = None) -> Iterator[logging.Logger]:
    req_id = request_id or str(uuid.uuid4())
    scoped_logger = logging.LoggerAdapter(logger, {"request_id": req_id})
    start = time.perf_counter()
    scoped_logger.info("request_started")
    try:
        yield scoped_logger  # type: ignore[misc]
    finally:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        scoped_logger.info("request_finished elapsed_ms=%s", elapsed_ms)


@contextmanager
def span(name: str, **attributes: str) -> Iterator[None]:
    if trace is None:
        yield
        return

    tracer = trace.get_tracer("chapter14.deployment")
    with tracer.start_as_current_span(name) as active_span:
        for key, value in attributes.items():
            active_span.set_attribute(key, value)
        yield

