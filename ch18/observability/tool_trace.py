from __future__ import annotations

from contextlib import contextmanager
from time import perf_counter


@contextmanager
def tool_span(trace_id: str, tool_name: str):
    start = perf_counter()
    print(f"[tool-start] trace_id={trace_id} tool={tool_name}")
    try:
        yield
    finally:
        elapsed_ms = round((perf_counter() - start) * 1000, 2)
        print(f"[tool-end] trace_id={trace_id} tool={tool_name} elapsed_ms={elapsed_ms}")
