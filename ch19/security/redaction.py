from __future__ import annotations

import re


PATTERNS: dict[str, str] = {
    "EMAIL": r"[\w\.-]+@[\w\.-]+\.\w+",
    "PHONE": r"\b(?:\+?\d{1,2}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4}\b",
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
}


def redact_sensitive_text(text: str) -> str:
    out = text
    for label, pattern in PATTERNS.items():
        out = re.sub(pattern, f"[REDACTED_{label}]", out)
    return out
