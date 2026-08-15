# Code Examples

This folder contains chapter-wise examples that mirror the manuscript.

## Layout

- `ch01/` - Chapter 1 examples
- `ch02/` - Chapter 2 examples
- `ch03/` - Chapter 3 examples

Within each chapter folder:

- `langgraph/` contains LangGraph-based examples
- `agent-framework/` contains Microsoft Agent Framework examples in `.NET/C#`
- `crewai/` appears where a CrewAI or LCNC example is useful for contrast

## Installation

### Python examples (LangGraph, CrewAI)

```bash
pip install -r code/requirements-langgraph-crewai.txt
```

### .NET examples (Microsoft Agent Framework)

The Agent Framework samples use `.NET/C#` — there are no pip packages to install
for them. You need the [.NET 10 SDK](https://dotnet.microsoft.com/download) or later.

Restore NuGet packages and run a sample from the **repository root**:

```bash
# Chapter 1
dotnet restore code\ch01\agent-framework\Chapter01.AgentFramework.csproj
dotnet run    --project code\ch01\agent-framework\Chapter01.AgentFramework.csproj

# Chapter 2
dotnet restore code\ch02\agent-framework\Chapter02.AgentFramework.csproj
dotnet run    --project code\ch02\agent-framework\Chapter02.AgentFramework.csproj

# Chapter 3
dotnet restore code\ch03\agent-framework\Chapter03.AgentFramework.csproj
dotnet run    --project code\ch03\agent-framework\Chapter03.AgentFramework.csproj
```

Each chapter folder contains its own `README.md` with a description of what the
sample demonstrates and any chapter-specific notes.

The Agent Framework examples follow the OpenAI-backed chat client pattern from the
official Microsoft Agent Framework docs and samples.

## Environment variables

Most examples expect OpenAI-compatible credentials:

```bash
OPENAI_API_KEY=...
OPENAI_CHAT_MODEL_NAME=gpt-4.1-mini
```

Some examples are intentionally light on infrastructure so readers can focus on orchestration patterns before dealing with production concerns such as secret stores, telemetry, or deployment packaging.
