# Chapter 18 — Enterprise Assistant Build

## What these artifacts demonstrate

- `api\assistant_controller.py` — API-style entrypoint wiring input checks, orchestration, and safe error handling.
- `orchestration\assistant_orchestrator.py` — practical flow across retrieval, memory, policy, tool routing, and response generation.
- `orchestration\tool_router.py` + `orchestration\fallbacks.py` — tool planning with policy-aware fallbacks and deterministic dry-run outputs.
- `retrieval\*.py` — hybrid retrieval scaffold (lexical + vector + merge + rerank + context build + index build).
- `memory\*.py` — session + durable memory with governance controls.
- `security\*.py` — execution policy engine and tool authorization checks.
- `guardrails\*.py` — input, execution, response, and output filters.
- `generation\response_generator.py` + `generation\user_safe_errors.py` — response composition and user-safe error mapping.
- `observability\trace_context.py` + `observability\tool_trace.py` — request/tool tracing primitives for audits.
- `evaluation\run_regression.py` + `evaluation\thresholds.yaml` — repeatable regression gate with sample cases.
- `evaluation\datasets\*.jsonl` — sample tiered datasets for high-, medium-, and low-risk regression exercises.
- `config\execution_policy.yaml` — default enterprise policy knobs for this scaffold.
- `tools\registry.py`, `tools\schemas.py`, and `tools\executors\mock_executor.py` — tool metadata, contracts, and dry-run execution adapters.
- `ci\eval_gate.ps1` — CI gate script that fails builds when regression thresholds are missed.
- `deploy\*` — release rings, artifact manifest, promotion, rollback policy, and rollback executor samples.
- `ops\*` — SLO definitions, escalation packet builder, and incident runbook starter.
- `agent-framework\Program.cs` + `agent-framework\Chapter18.AgentFramework.csproj` — Microsoft Agent Framework companion in dry-run-safe mode.

## Quick run

```bash
python code\ch18\api\assistant_controller.py
python code\ch18\evaluation\run_regression.py
python code\ch18\deploy\promotion_controller.py
python code\ch18\deploy\rollback_executor.py
dotnet run --project code\ch18\agent-framework\Chapter18.AgentFramework.csproj
```

## Notes

- All examples are designed for dry-run/sample behavior (no secrets required).
- Policy, threshold, and rollout files are intentionally small so teams can customize quickly.
