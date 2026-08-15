# Chapter 16 — Enterprise Retrieval and Agent Orchestration

## What these artifacts demonstrate

- `langgraph\gateway_routing.py` — policy-aware gateway routing for cost, latency, and compliance constraints.
- `langgraph\vector_db_comparison.py` — practical decision matrix for selecting a vector platform by enterprise priorities.
- `langgraph\hybrid_search_rag.py` — hybrid lexical + semantic retrieval with reciprocal-rank fusion and grounded response generation.
- `langgraph\semantic_cache.py` — semantic cache with policy-version keys, TTL, and confidence gating.
- `langgraph\observability_trace.py` — trace/correlation logging pattern for production incident and SRE workflows.
- `agent-framework\Program.cs` — Microsoft Agent Framework assistant using retrieval and policy tools with dry-run fallback.
- `agent-framework\SemanticKernelPlugin.cs` — Semantic Kernel-style enterprise plugin functions.
- `agent-framework\SKWithAzureAISearch.cs` — Azure AI Search adapter with mock corpus fallback when credentials are absent.

## Run

```bash
python code\ch16\langgraph\gateway_routing.py
python code\ch16\langgraph\vector_db_comparison.py
python code\ch16\langgraph\hybrid_search_rag.py
python code\ch16\langgraph\semantic_cache.py
python code\ch16\langgraph\observability_trace.py
dotnet run --project code\ch16\agent-framework\Chapter16.AgentFramework.csproj
```

## Notes

- Python examples use in-memory sample data and do not require secrets.
- The .NET sample runs in dry-run mode automatically when `OPENAI_API_KEY` is not set.
- Set `AZURE_SEARCH_ENDPOINT`, `AZURE_SEARCH_KEY`, and `AZURE_SEARCH_INDEX` to switch retrieval mode messaging from mock to configured.
