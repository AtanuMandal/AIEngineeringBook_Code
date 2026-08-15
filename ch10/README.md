# Chapter 10 — AI System Design Patterns

## What these examples demonstrate

- `langgraph\router_pattern.py` shows intent routing through graph edges instead of large handler conditionals.
- `langgraph\research_agent.py` shows a research-and-analysis workflow that ends in a structured Markdown report.
- `langgraph\guardrail_pattern.py` shows input and output guardrails for prompt injection, PII, and unsafe model output.
- `agent-framework\Program.cs` shows a full enterprise assistant pattern with identity lookup, knowledge retrieval, ticketing, escalation, and interaction logging.

## Key concepts

- Router pattern for clean intent-based dispatch
- Research and analysis agents that separate retrieval, reasoning, and reporting
- Guardrails around both inputs and outputs
- Enterprise assistant design with identity, knowledge, workflow actions, and escalation

## Run

```bash
python code\ch10\langgraph\router_pattern.py
python code\ch10\langgraph\research_agent.py
python code\ch10\langgraph\guardrail_pattern.py
dotnet run --project code\ch10\agent-framework\Chapter10.AgentFramework.csproj
```
