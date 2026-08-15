from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TenantContext:
    tenant_id: str
    user_id: str
    allowed_domains: list[str] = field(default_factory=list)
    blocked_terms: list[str] = field(default_factory=list)


def build_tenant_context(request_tenant_id: str, user_id: str, policy: dict) -> TenantContext:
    sec = policy.get("security", {})
    return TenantContext(
        tenant_id=request_tenant_id,
        user_id=user_id,
        allowed_domains=[str(v) for v in sec.get("allowed_domains", [])],
        blocked_terms=[str(v) for v in sec.get("blocked_terms", [])],
    )
