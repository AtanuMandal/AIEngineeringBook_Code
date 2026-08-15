# Chapter 18 Incident Runbook (Starter)

## Scope

Enterprise assistant service incidents involving reliability, policy compliance, or rollout regressions.

## First 15 minutes

1. Confirm user impact and affected tenant(s).
2. Check current release ring and latest promotion decision.
3. Compare current telemetry against `ops/slo_definitions.yaml`.
4. If thresholds are breached, trigger rollback workflow (`deploy/rollback_executor.py`).

## Evidence to capture

- Trace IDs from request and tool execution logs
- Guardrail decision logs (input, execution, output filters)
- Relevant policy evaluation outcomes
- Timeline of promotion/rollback actions

## Escalation

Use `ops/escalation_packet_builder.py` to prepare a handoff packet for on-call and domain owners.

## Recovery verification

- Health checks stable
- Error rate back under rollback trigger
- Regression gate (`ci/eval_gate.ps1`) passing
