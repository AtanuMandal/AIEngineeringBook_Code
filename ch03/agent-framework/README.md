# Chapter 3 — Microsoft Agent Framework sample

## What this sample shows

Chapter 3 explains how large language models work, including how they generate
structured output when the prompt and instructions are designed for it.
This sample demonstrates an agent that is instructed to return a valid JSON
object rather than prose, and shows how to deserialize that output into a
typed C# class.

The agent classifies an incoming engineering support request into a structured
`Classification` record with three fields: `category`, `urgency`, and
`explanation`. The sample then deserialises and pretty-prints the result,
making the structured nature of the output visible.

**Sample agent:** `StructuredClassifier`  
**Pattern:** Structured-output agent — JSON response deserialized into a typed record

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
dotnet run --project code\ch03\agent-framework\Chapter03.AgentFramework.csproj
```

## Expected output

Pretty-printed JSON similar to:

```json
{
  "category": "Incident",
  "urgency": "High",
  "explanation": "A checkout failure after a production release is a customer-facing regression requiring immediate investigation."
}
```

Exact wording varies by model response, but the structure — and the three keys —
must be present. If the agent returns malformed JSON the sample throws an
`InvalidOperationException` so the failure is explicit rather than silent.

## Key source files

| File | Purpose |
|---|---|
| `Program.cs` | Entry point — runs the agent, deserializes the JSON response, prints it |
| `Chapter03.AgentFramework.csproj` | Project file — references `Microsoft.Agents.AI.OpenAI` |

## Structured output design notes

- The system instructions mandate `category`, `urgency`, and `explanation` keys.
- `System.Text.Json` deserializes the raw response text into a `Classification` record.
- An explicit null-check after deserialization catches cases where the model
  returns text that cannot be parsed, converting a silent data loss into a loud
  failure — a pattern worth carrying into production agents.

## NuGet packages

| Package | Version |
|---|---|
| `Microsoft.Agents.AI.OpenAI` | `1.6.0-*` |
