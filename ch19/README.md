# Chapter 19 — Enterprise Research Agent (Hands-On Scaffold)

This chapter ships a practical, dry-run research-agent scaffold you can extend for real enterprise deployments.

## Included artifacts

- `research_agent.py` — end-to-end orchestrator pipeline (policy -> planning -> search -> reflection -> generation).
- `schemas\research_request.py` and `schemas\research_result.py` — core input/output contracts.
- `config\research_policy.yaml` — tenant-safe defaults (allowed domains, provider order, retries, retention).
- `tools\web_search_tool.py` + `search\*` — deterministic search stubs, query rewriting, provider routing, evidence ranking.
- `reasoning\*` and `generation\*` — reflection, decision routing, response building, validation, rendering.
- `reliability\*` — failure taxonomy, retry policy, execution guards, idempotency guardrails.
- `security\*` and `governance\*` — domain restrictions, redaction, tenant context, retention enforcement.
- `observability\telemetry.py` and `storage\research_record_store.py` — trace-friendly logging and durable JSONL records.
- `evaluation\research_eval_suite.py` — small offline evaluation suite for chapter exercises.
- `agent-framework\Program.cs` and `.csproj` — .NET companion sample with dry-run mode.

## Quick run (Python)

```bash
python code\ch19\research_agent.py
python code\ch19\evaluation\research_eval_suite.py
```

## Quick run (.NET)

```bash
dotnet run --project code\ch19\agent-framework\Chapter19.AgentFramework.csproj
```

If `OPENAI_API_KEY` is absent, both Python and .NET examples stay in dry-run/sample mode.
