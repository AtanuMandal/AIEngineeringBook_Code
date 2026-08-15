# Maintenance Checklist (Fine-Tuned Model)

- [ ] Confirm training data lineage and policy version tags are current.
- [ ] Re-run automated evaluation (`evaluate_finetuned_model.py`) on latest holdout set.
- [ ] Complete human review using `human_eval_rubric.md`.
- [ ] Compare drift metrics against `drift_monitoring_queries.sql` thresholds.
- [ ] Verify rollback target from `rollback_playbook.md` is healthy and deployable.
- [ ] Record release decision, approver, and timestamp in change log/ticket.
