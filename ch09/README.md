# Chapter 9 — Multi-Agent Systems

## What these examples demonstrate

- `langgraph\supervisor_workers.py` shows a supervisor-worker pattern where a coordinator routes work across research, analysis, and writing specialists.
- `langgraph\shared_memory_agents.py` shows two specialists reading from and writing to shared context instead of repeatedly rebuilding state from scratch.
- `crewai\specialized_agents_crew.py` shows specialized roles in a sequential CrewAI pipeline.
- `agent-framework\Program.cs` shows explicit orchestration where one Microsoft Agent Framework agent gathers evidence and a second agent synthesizes it.

## Key concepts

- Supervisor and worker coordination
- Shared memory and reusable context
- Specialized roles with clear boundaries
- Multi-agent orchestration where output from one agent feeds the next
- Guarding against unnecessary complexity with explicit routing and iteration caps

## Run

```bash
python code\ch09\langgraph\supervisor_workers.py
python code\ch09\langgraph\shared_memory_agents.py
python code\ch09\crewai\specialized_agents_crew.py
dotnet run --project code\ch09\agent-framework\Chapter09.AgentFramework.csproj
```

