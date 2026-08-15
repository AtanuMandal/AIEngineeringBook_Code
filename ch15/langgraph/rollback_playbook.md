# Rollback Playbook (Chapter 15)

## Trigger Conditions

- Safety incident rate exceeds approved threshold.
- Human evaluation blocks release.
- Live KPI regression (accuracy or containment) exceeds SLA.

## Rollback Steps

1. Freeze traffic shift to the fine-tuned model.
2. Route 100% traffic to last known stable model (`baseline-production`).
3. Invalidate fine-tuned model cache keys and session routing hints.
4. Verify health checks, policy compliance probes, and incident queue status.
5. Notify stakeholders (on-call, compliance, product owner).
6. Open post-incident review with root cause and preventive actions.

## Exit Criteria

- Baseline model stable for agreed observation window.
- Incident severity reduced to acceptable level.
- Corrective action plan approved by engineering + governance owners.
