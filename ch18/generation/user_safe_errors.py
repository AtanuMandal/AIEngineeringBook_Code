from __future__ import annotations


def to_user_safe_error(exc: Exception) -> dict[str, str]:
    return {
        "status": "error",
        "error_code": "assistant_runtime_error",
        "message": "The assistant could not complete the request. Please retry or contact support.",
        "detail": exc.__class__.__name__,
    }
