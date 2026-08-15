# Chapter 7 — Tool Calling and External Integrations

## What these examples demonstrate

- `langchain\tool_calling_middleware.py` shows a LangChain-style tool-calling agent with middleware that validates inputs, logs invocations, and tracks per-tool usage counts.
- `langgraph\tool_node_hitl.py` shows explicit `ToolNode` orchestration, including a human-in-the-loop checkpoint built with `interrupt()` for high-risk actions.
- `agent-framework\Program.cs` shows Microsoft Agent Framework tool orchestration with secure instructions, retry logic, and structured tool-failure handling.

## Key concepts

- Tool calling with grounded, schema-aware interfaces
- Middleware and interception for validation, logging, and rate-limit awareness
- Explicit `ToolNode` control instead of hiding tool execution inside a monolithic loop
- Human-in-the-loop (HITL) pauses for sensitive actions
- Secure tool execution with audit logging, retries, and safe failure behavior

## Run

```bash
python code\ch07\langchain\tool_calling_middleware.py
python code\ch07\langgraph\tool_node_hitl.py
dotnet run --project code\ch07\agent-framework\Chapter07.AgentFramework.csproj
```

