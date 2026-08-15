from __future__ import annotations

import time
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass(frozen=True)
class GuardWindow:
    started_at: float
    timeout_seconds: float

    def elapsed_seconds(self) -> float:
        return time.perf_counter() - self.started_at

    def is_expired(self) -> bool:
        return self.elapsed_seconds() > self.timeout_seconds


@contextmanager
def guarded_execution(timeout_seconds: float = 8.0):
    window = GuardWindow(started_at=time.perf_counter(), timeout_seconds=timeout_seconds)
    yield window
    if window.is_expired():
        raise TimeoutError(f"Execution exceeded timeout: {timeout_seconds}s")
