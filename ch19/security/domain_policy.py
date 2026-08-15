from __future__ import annotations

from urllib.parse import urlparse


def is_domain_allowed(url: str, allowed_domains: list[str]) -> bool:
    netloc = urlparse(url).netloc.lower()
    for domain in allowed_domains:
        d = domain.lower().strip()
        if netloc == d or netloc.endswith(f".{d}"):
            return True
    return False
