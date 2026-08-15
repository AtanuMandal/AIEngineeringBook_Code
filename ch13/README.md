# Chapter 13 — Security, Governance, and Compliance

## What these examples demonstrate

- `langgraph\injection_defense.py` shows defense-in-depth for prompt injection: delimiter framing, input filtering, secondary tool-call validation, and output filtering.
- `langgraph\pii_redaction_pipeline.py` shows a pre-context data leakage control pipeline that classifies and redacts common PII patterns before LLM use.
- `langgraph\audit_trail.py` shows trace context, correlation IDs, append-only audit events, and query patterns for incident/compliance workflows.
- `agent-framework\Program.cs` shows policy-gated tool access and auditable tool execution in a Microsoft Agent Framework assistant.

## Run

```bash
python code\ch13\langgraph\injection_defense.py
python code\ch13\langgraph\pii_redaction_pipeline.py
python code\ch13\langgraph\audit_trail.py
dotnet run --project code\ch13\agent-framework\Chapter13.AgentFramework.csproj
```
