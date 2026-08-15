# Chapter 17 — Multi-Agent Runtime and Enterprise Orchestration

## What these artifacts demonstrate

- `langgraph\persistent_agent_runtime.py` — durable runtime state with SQLite-backed checkpoints, replay-safe task handling, and tenant-scoped sessions.
- `langgraph\multimodal_event_router.py` — enterprise event intake for text/image/audio events with policy-aware routing and dry-run-safe handlers.
- `langgraph\ai_os_control_plane.py` — control-plane style capability registry, approval gates, and execution planning for AI operating model governance.
- `langgraph\collaboration_policy_matrix.py` — role-to-agent collaboration matrix with enforceable action permissions and escalation guidance.
- `langgraph\enterprise_control_plane.py` — business-metric-aware control plane sketch for scaling governed automation across teams.
- `langgraph\autonomy_guardrails.py` — pre-execution risk scoring and approval checks for autonomous actions.
- `langgraph\evaluation_harness.py` — scenario-based release scoring with regression thresholds for future-facing automation.
- `langgraph\platform_blueprint.py` — reusable platform-module blueprint covering gateway, orchestration, evaluation, and audit capabilities.
- `langgraph\sample_events.json` — sample multimodal events used by the router.
- `langgraph\collaboration_policy_matrix.csv` — sample policy matrix data.
- `agent-framework\Program.cs` — Microsoft Agent Framework workflow for control-plane decisions with policy tools and dry-run fallback.
- `agent-framework\Chapter17.AgentFramework.csproj` — minimal project file for the C# sample.

## Run

```bash
python code\ch17\langgraph\persistent_agent_runtime.py
python code\ch17\langgraph\multimodal_event_router.py
python code\ch17\langgraph\ai_os_control_plane.py
python code\ch17\langgraph\collaboration_policy_matrix.py
python code\ch17\langgraph\enterprise_control_plane.py
python code\ch17\langgraph\autonomy_guardrails.py
python code\ch17\langgraph\evaluation_harness.py
python code\ch17\langgraph\platform_blueprint.py
dotnet run --project code\ch17\agent-framework\Chapter17.AgentFramework.csproj
```

## Notes

- Python examples are runnable without secrets and use local sample data.
- The .NET sample runs in dry-run mode when `OPENAI_API_KEY` is missing.
