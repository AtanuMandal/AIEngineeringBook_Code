from __future__ import annotations

from enum import Enum


class FailureType(str, Enum):
    TIMEOUT = "timeout"
    TRANSIENT_NETWORK = "transient_network"
    POLICY_BLOCK = "policy_block"
    VALIDATION_ERROR = "validation_error"
    UNKNOWN = "unknown"
