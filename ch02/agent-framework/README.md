# Chapter 2 — Microsoft Agent Framework sample

## What this sample shows

Chapter 2 traces the history of AI and LLMs and uses this context to motivate
why modern agents need *governed* tool use — not just raw capability.
This sample introduces a tool-enabled agent that is constrained by an enterprise
policy lookup function, illustrating the tight relationship between capability
(tool calling) and guardrails (policy enforcement).

The agent is given a `GetPolicy` function via `AIFunctionFactory.Create`.
When asked about production-action constraints, the agent calls the tool to
retrieve the applicable policy text rather than inventing an answer.

**Sample agent:** `PolicyAssistant`  
**Pattern:** Tool-calling agent with a grounded, deterministic local function

## Prerequisites

| Requirement | Notes |
|---|---|
| [.NET 10 SDK](https://dotnet.microsoft.com/download) or later | `dotnet --version` to verify |
| OpenAI API key | Set as `OPENAI_API_KEY` environment variable |

## Environment variables

```bash
# Required
OPENAI_API_KEY=sk-...

# Optional — defaults to gpt-4.1-mini
OPENAI_CHAT_MODEL_NAME=gpt-4.1-mini
```

## Run

From the **repository root**:

```bash
dotnet run --project code\ch02\agent-framework\Chapter02.AgentFramework.csproj
```

## Expected output

A grounded policy statement derived from the `security` section returned by the
`GetPolicy` tool, incorporated into a natural-language answer. The agent should
not invent policy text beyond what the tool returns.

## Key source files

| File | Purpose |
|---|---|
| `Program.cs` | Entry point — defines the `GetPolicy` tool, creates the agent, runs one turn |
| `Chapter02.AgentFramework.csproj` | Project file — references `Microsoft.Agents.AI.OpenAI` |

## How tool calling works in this sample

```
User question
    └── Agent decides a tool call is needed
            └── GetPolicy("security") is invoked locally
                    └── Returns the policy string
                            └── Agent incorporates it into the final response
```

`AIFunctionFactory.Create` inspects the method's `[Description]` attributes to
build the function schema the model uses when deciding whether and how to call
the tool.

## NuGet packages

| Package | Version |
|---|---|
| `Microsoft.Agents.AI.OpenAI` | `1.6.0-*` |
