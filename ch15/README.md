# Chapter 15 — Fine-Tuning and Enterprise Adaptation

## What these artifacts demonstrate

- `langgraph\decision_helper.py` — a LangGraph routing helper that decides when base models are enough vs. when to use a specialized adapter.
- `langgraph\prepare_training_data.py` + `langgraph\sample_training_pairs.jsonl` — practical data prep and validation flow for supervised fine-tuning pairs.
- `langgraph\lora_concept_demo.py` + `langgraph\train_domain_adapter.py` — adapter-style tuning concepts (LoRA intuition + dry-run-safe training plan).
- `langgraph\openai_finetune_submit.py` — OpenAI fine-tune submission wrapper with dry-run mode when `OPENAI_API_KEY` is absent.
- `langgraph\evaluate_finetuned_model.py` + `langgraph\eval_manifest.yaml` + `langgraph\human_eval_rubric.md` — automated + human evaluation starter kit.
- `langgraph\drift_monitoring_queries.sql`, `langgraph\maintenance_checklist.md`, `langgraph\rollback_playbook.md` — operations, monitoring, and rollback guidance.
- `agent-framework\Program.cs` + `agent-framework\Chapter15.AgentFramework.csproj` — Microsoft Agent Framework sample for adaptation governance.

## Run

```bash
python code\ch15\langgraph\decision_helper.py
python code\ch15\langgraph\prepare_training_data.py
python code\ch15\langgraph\lora_concept_demo.py
python code\ch15\langgraph\train_domain_adapter.py
python code\ch15\langgraph\openai_finetune_submit.py
python code\ch15\langgraph\evaluate_finetuned_model.py
dotnet run --project code\ch15\agent-framework\Chapter15.AgentFramework.csproj
```

## Notes

- Python examples are designed to run safely without secrets.
- OpenAI submission uses dry-run behavior by default if `OPENAI_API_KEY` is not set.
- Use `code\requirements-langgraph-crewai.txt` as the Python package baseline.
