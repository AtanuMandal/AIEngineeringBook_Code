# Chapter 20 — Enterprise Readiness, Release Gates, and Operational Control

## What these artifacts demonstrate

- `langgraph\readiness_config.yaml` — release gates, thresholds, and sample metrics used as readiness-as-code input.
- `langgraph\readiness_checklist.py` — aggregates gate outcomes and emits `go`, `conditional_go`, or `no_go` decisions.
- `langgraph\eval_regression.py` — compares baseline vs candidate responses and reports regression rate.
- `langgraph\prompt_injection_scanner.py` — scans prompts/documents for common injection patterns and severity.
- `langgraph\cost_tracker.py` — computes per-model and total daily spend from sample or file-based usage logs.
- `agent-framework\Program.cs` — Microsoft Agent Framework readiness assistant with dry-run-safe behavior.
- `agent-framework\Chapter20.AgentFramework.csproj` — project file for the C# sample.

## Run

```bash
python code\ch20\langgraph\readiness_checklist.py
python code\ch20\langgraph\eval_regression.py
python code\ch20\langgraph\prompt_injection_scanner.py
python code\ch20\langgraph\cost_tracker.py
dotnet run --project code\ch20\agent-framework\Chapter20.AgentFramework.csproj
```

## Notes

- Python scripts use sample data by default and can run without secrets.
- The .NET sample switches to dry-run mode when `OPENAI_API_KEY` is not set.
- Use JSON-compatible YAML in `readiness_config.yaml` for dependency-free parsing.
