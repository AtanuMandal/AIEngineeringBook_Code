from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib


@dataclass(frozen=True)
class SearchHit:
    title: str
    url: str
    snippet: str
    provider: str
    published_at: datetime


class WebSearchTool:
    """Deterministic dry-run search provider for chapter demos."""

    def search(self, query: str, provider: str, max_results: int = 4) -> list[SearchHit]:
        hits: list[SearchHit] = []
        for idx in range(max_results):
            digest = hashlib.md5(f"{provider}:{query}:{idx}".encode("utf-8")).hexdigest()[:8]
            domain = "docs.example.com" if idx % 2 == 0 else "standards.example.org"
            hits.append(
                SearchHit(
                    title=f"{provider} result {idx + 1} for {query}",
                    url=f"https://{domain}/research/{digest}",
                    snippet=(
                        f"Evidence from {provider}. Query='{query}'. "
                        f"Operational note #{idx + 1} for enterprise teams."
                    ),
                    provider=provider,
                    published_at=datetime.now(timezone.utc),
                )
            )
        return hits
