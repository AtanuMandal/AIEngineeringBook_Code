# Chapter 8 — Planning, Reasoning, and Reflection

## What these examples demonstrate

- `langgraph\reflection_agent.py` shows a self-critique loop where a draft is reviewed and revised until quality is acceptable.
- `langgraph\task_decomposition.py` shows explicit decomposition of a broad objective into smaller executable subtasks.
- `crewai\reflection_crew.py` shows a reflection-oriented CrewAI pipeline with Researcher, Writer, and Critic roles.
- `agent-framework\Program.cs` shows multi-turn deliberate planning in Microsoft Agent Framework using decomposition, evaluation, cost estimation, and refinement tools.

## Key concepts

- Reflection loops to improve first-pass outputs
- Structured critique with explicit revision criteria
- Task decomposition for broad or ambiguous goals
- Multi-step execution where intermediate results stay inspectable
- Cost-versus-quality thinking when refining plans under constraints

## Run

```bash
python code\ch08\langgraph\reflection_agent.py
python code\ch08\langgraph\task_decomposition.py
python code\ch08\crewai\reflection_crew.py
dotnet run --project code\ch08\agent-framework\Chapter08.AgentFramework.csproj
```

