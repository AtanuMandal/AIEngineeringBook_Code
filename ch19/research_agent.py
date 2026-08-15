from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from generation.renderer import render_markdown
from generation.result_builder import build_result
from generation.validator import validate_result
from governance.data_retention import enforce_retention
from observability.telemetry import build_telemetry, new_context
from planning.planner import build_plan
from reasoning.decision_policy import choose_decision
from reasoning.reflector import reflect_on_evidence
from reliability.idempotency import IdempotencyLedger
from search.evidence_ranker import rank_evidence
from search.provider_router import route_providers
from search.query_rewriter import rewrite_queries
from schemas.research_request import ResearchRequest
from security.domain_policy import is_domain_allowed
from security.redaction import redact_sensitive_text
from security.tenant_context import build_tenant_context
from storage.research_record_store import ResearchRecordStore
from tools.web_search_tool import WebSearchTool


def load_policy(file_path: Path) -> dict[str, Any]:
    try:
        import yaml  # type: ignore

        with file_path.open("r", encoding="utf-8") as handle:
            return yaml.safe_load(handle) or {}
    except Exception:
        policy: dict[str, Any] = {"search": {}, "security": {}, "governance": {}, "quality": {}}
        section = None
        list_key: str | None = None
        for raw in file_path.read_text(encoding="utf-8").splitlines():
            line = raw.rstrip()
            if not line or line.strip().startswith("#"):
                continue
            if line.endswith(":") and not line.startswith(" "):
                section = line[:-1]
                list_key = None
                policy.setdefault(section, {})
                continue
            if line.strip().startswith("-") and section:
                if list_key is None:
                    continue
                policy[section].setdefault(list_key, []).append(line.split("-", 1)[1].strip())
                continue
            if ":" in line and section:
                k, v = [part.strip() for part in line.split(":", 1)]
                if not v:
                    list_key = k
                    policy[section].setdefault(k, [])
                    continue
                list_key = None
                parsed: Any = v
                if v.isdigit():
                    parsed = int(v)
                elif v.lower() in {"true", "false"}:
                    parsed = v.lower() == "true"
                policy[section][k] = parsed
        return policy


class ResearchAgent:
    def __init__(self, policy_path: Path) -> None:
        self.policy = load_policy(policy_path)
        self.logger = build_telemetry()
        self.search_tool = WebSearchTool()
        self.idempotency = IdempotencyLedger(ttl_minutes=120)
        self.store = ResearchRecordStore(policy_path.parent.parent / "storage" / "research_records.jsonl")

    def run(self, request: ResearchRequest) -> str:
        context = new_context(tenant_id=request.tenant_id, request_id=request.request_id)
        log = type(self.logger)(self.logger.logger, {"trace_id": context.trace_id, "tenant_id": context.tenant_id})
        log.info("request_received id=%s topic=%s", request.request_id, request.topic)

        if not self.idempotency.claim(request.request_id):
            return "Duplicate request ignored by idempotency ledger."

        tenant = build_tenant_context(request.tenant_id, request.user_id, self.policy)
        blocked_hit = next((term for term in tenant.blocked_terms if term.lower() in request.topic.lower()), None)
        if blocked_hit:
            return f"Request blocked by tenant policy term: {blocked_hit}"

        _ = build_plan(request)
        queries = rewrite_queries(request)
        providers = route_providers(self.policy)

        ranked = []
        for query in queries:
            for provider in providers:
                hits = self.search_tool.search(query, provider, max_results=request.max_results)
                filtered = [h for h in hits if is_domain_allowed(h.url, tenant.allowed_domains)]
                ranked.extend(rank_evidence(query, filtered))

        ranked = sorted(ranked, key=lambda item: item.score, reverse=True)
        reflection = reflect_on_evidence(request.normalized_terms()[:6], ranked)
        min_conf = float(self.policy.get("quality", {}).get("min_top_score", 0.35))
        status, reason = choose_decision(reflection, min_confidence=min_conf)

        result = build_result(
            request_id=request.request_id,
            tenant_id=request.tenant_id,
            status=status,
            decision_reason=reason,
            ranked=ranked,
            missing_topics=reflection.missing_topics,
        )

        if self.policy.get("governance", {}).get("redact_pii", True):
            result = type(result)(
                **{**result.__dict__, "summary": redact_sensitive_text(result.summary), "findings": [redact_sensitive_text(f) for f in result.findings]}
            )

        valid, issues = validate_result(
            result,
            min_citations=int(self.policy.get("quality", {}).get("min_citations", 2)),
            min_top_score=min_conf,
        )
        if not valid:
            result = type(result)(
                **{
                    **result.__dict__,
                    "status": "insufficient_evidence",
                    "decision_reason": f"Validation issues: {', '.join(issues)}",
                }
            )

        self.store.append(result)
        retention_days = int(self.policy.get("governance", {}).get("retention_days", 30))
        removed = enforce_retention(self.store.file_path, retention_days)
        log.info(
            "request_completed status=%s citations=%s retention_pruned=%s",
            result.status,
            len(result.citations),
            removed,
        )

        return render_markdown(result)


def _sample_request() -> ResearchRequest:
    return ResearchRequest(
        request_id="req-ch19-001",
        tenant_id="tenant-finance",
        user_id="analyst-007",
        topic="enterprise research agent governance",
        objective="Build a practical rollout checklist for cross-team adoption",
        constraints=["cite controls", "call out reliability patterns"],
        max_results=3,
    )


if __name__ == "__main__":
    root = Path(__file__).parent
    agent = ResearchAgent(root / "config" / "research_policy.yaml")
    output = agent.run(_sample_request())
    print(output)

    eval_script = root / "evaluation" / "research_eval_suite.py"
    print("\n--- Eval suite preview ---")
    print(json.dumps({"path": str(eval_script), "hint": "Run eval suite directly for full report."}, indent=2))
