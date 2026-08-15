# Chapter 12 — Performance Optimization and Cost Engineering

## What these examples demonstrate

- `langgraph\semantic_cache.py` shows semantic + prompt-level caching to reduce repeat token spend.
- `langgraph\parallel_tools.py` shows parallel tool fan-out/fan-in for lower end-to-end latency.
- `langgraph\streaming_sample.py` shows incremental streaming updates from a LangGraph workflow.
- `langgraph\model_router.py` shows complexity-based model routing for cost/performance balance.
- `langgraph\gateway_routing.py` shows policy-driven gateway routing with budget/latency controls and fallback.
- `langgraph\optimization_runner.py` compares baseline vs optimization strategies with simple cost/latency metrics.
- `agent-framework\Program.cs` shows budget-aware model usage in Microsoft Agent Framework.

## Run

```bash
python code\ch12\langgraph\semantic_cache.py
python code\ch12\langgraph\parallel_tools.py
python code\ch12\langgraph\streaming_sample.py
python code\ch12\langgraph\model_router.py
python code\ch12\langgraph\gateway_routing.py
python code\ch12\langgraph\optimization_runner.py
dotnet run --project code\ch12\agent-framework\Chapter12.AgentFramework.csproj
```

