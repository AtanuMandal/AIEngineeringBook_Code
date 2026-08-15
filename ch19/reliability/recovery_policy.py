from __future__ import annotations

from reliability.failure_types import FailureType


def recovery_action(failure_type: FailureType) -> str:
    if failure_type in {FailureType.TIMEOUT, FailureType.TRANSIENT_NETWORK}:
        return "retry"
    if failure_type == FailureType.VALIDATION_ERROR:
        return "repair_then_retry"
    if failure_type == FailureType.POLICY_BLOCK:
        return "escalate"
    return "abort"
