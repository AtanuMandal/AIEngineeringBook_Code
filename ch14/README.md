# Chapter 14 — Deploying Agentic Systems

## What these artifacts demonstrate

- `langgraph\service_entry.py` — a deployment-oriented service shell for an agent endpoint with health and readiness probes.
- `langgraph\observability_hooks.py` — lightweight logging + tracing hooks (OpenTelemetry-aware, with a no-op fallback).
- `deployment\docker-compose.yml` — local packaging for a Python agent service and a .NET Agent Framework worker.
- `deployment\k8s-deployment.yaml` — Kubernetes deployment/service with readiness, liveness, config, and rollout-safe settings.
- `deployment\readiness_config.yaml` — explicit operational readiness gates and release criteria.
- `agent-framework\Program.cs` — builder-style Microsoft Agent Framework sample with deployment metadata + readiness report.
- `agent-framework\Chapter14.AgentFramework.csproj` — minimal project file for running the C# sample.

## Prototype-to-production themes

- Service boundaries around agent logic (`/invoke`, `/healthz`, `/readyz`)
- Deployment packaging (Compose + Kubernetes)
- Observability defaults (structured logs, trace context, request IDs)
- Readiness as code (startup/dependency/ops gates before traffic)

## Quick run

```bash
python code\ch14\langgraph\service_entry.py
dotnet run --project code\ch14\agent-framework\Chapter14.AgentFramework.csproj
docker compose -f code\ch14\deployment\docker-compose.yml up --build
kubectl apply -f code\ch14\deployment\readiness_config.yaml
kubectl apply -f code\ch14\deployment\k8s-deployment.yaml
```

