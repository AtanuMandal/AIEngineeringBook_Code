# Chapter 11 — Reliability and Evaluation

## What these examples demonstrate

- `langgraph\golden_dataset_runner.py` runs a versioned golden dataset and writes timestamped reports for regression tracking.
- `langgraph\eval_pipeline.py` shows a compact behavioral evaluation pipeline with exact match, similarity, and LLM-as-judge style scoring.
- `langgraph\hallucination_checker.py` checks whether answer claims are grounded in retrieved context.
- `langgraph\langsmith_tracing.py` shows how to wrap evaluation steps with LangSmith tracing hooks.
- `langgraph\improvement_loop.py` turns weak evaluation results into a prioritized improvement queue.
- `agent-framework\Program.cs` demonstrates a Microsoft Agent Framework evaluator assistant with tracing and improvement-task tooling.

## Run

```bash
python code\ch11\langgraph\eval_pipeline.py
python code\ch11\langgraph\golden_dataset_runner.py
python code\ch11\langgraph\hallucination_checker.py
python code\ch11\langgraph\langsmith_tracing.py
python code\ch11\langgraph\improvement_loop.py
dotnet run --project code\ch11\agent-framework\Chapter11.AgentFramework.csproj
```

## Notes

- LangSmith tracing is optional and requires `LANGSMITH_API_KEY` and `LANGSMITH_TRACING=true`.
- LLM-backed judging can be layered in by replacing the heuristic judge in `eval_pipeline.py`.
