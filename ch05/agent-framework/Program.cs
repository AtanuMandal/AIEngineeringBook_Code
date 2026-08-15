// Chapter 5 — Architecture of Agentic Systems
//
// Microsoft Agent Framework (.NET) example: stateful multi-turn agent with tools.
//
// Key ideas demonstrated:
//   - A single AgentSession preserves full conversation history across turns.
//     This is the foundation of stateful, context-aware agentic interactions.
//   - Tools let the agent fetch grounded data before reasoning, modelling the
//     planner-executor pattern within a single agent boundary.
//   - Multi-turn conversation mirrors the agent loop: each user message is a
//     new observation that the agent incorporates into its running context.

using System.ComponentModel;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsIChatClient()
    .AsAIAgent(
        name: "ArchitectureAdvisor",
        instructions: """
            You are an enterprise AI architecture advisor.
            Before making any recommendation, use the available tools to look up
            relevant design patterns and reliability guidance.
            Keep each response focused and under 150 words.
            Always end with a concrete next step the team can take.
            """,
        tools:
        [
            AIFunctionFactory.Create(GetPatternDetails),
            AIFunctionFactory.Create(GetReliabilityGuidance),
        ]);

// One session — full conversation history is maintained automatically.
AgentSession session = await agent.CreateSessionAsync();

Console.WriteLine("=== Turn 1: Architecture Selection ===");
AgentResponse response = await agent.RunAsync(
    "What architecture pattern should I use for an AI agent that routes incoming support tickets?",
    session);
Console.WriteLine(response.Text);

Console.WriteLine("\n=== Turn 2: Reliability Deep-Dive ===");
response = await agent.RunAsync(
    "How do I make that architecture reliable when the LLM occasionally misroutes a ticket?",
    session);
Console.WriteLine(response.Text);

Console.WriteLine("\n=== Turn 3: Adding Human Oversight ===");
response = await agent.RunAsync(
    "Now add a human review step for any ticket the agent scores below 80% confidence.",
    session);
Console.WriteLine(response.Text);

// ── Tools ─────────────────────────────────────────────────────────────────────

static string GetPatternDetails(
    [Description("The architecture pattern to look up, e.g. 'router', 'supervisor', 'planner-executor'.")] string patternName)
{
    return patternName.ToLowerInvariant() switch
    {
        "router" =>
            "A router agent classifies requests and dispatches them to specialist handlers. " +
            "It does not execute tasks itself — only decides who should.",
        "supervisor" =>
            "A supervisor orchestrates worker agents. The supervisor assigns tasks, " +
            "collects results, and decides when the overall goal is met.",
        "planner-executor" =>
            "A planner decomposes the goal into steps; an executor runs each step. " +
            "An evaluator node can trigger replanning when quality is insufficient.",
        _ => $"No pattern details found for '{patternName}'."
    };
}

static string GetReliabilityGuidance(
    [Description("The reliability concern to look up, e.g. 'misrouting', 'hallucination', 'timeout'.")] string concern)
{
    return concern.ToLowerInvariant() switch
    {
        "misrouting" =>
            "Add a confidence score to routing decisions. Route to a human queue when " +
            "the score falls below the configured threshold.",
        "hallucination" =>
            "Add an output validator that checks the response against known constraints " +
            "or a retrieval source before it reaches the end user.",
        "timeout" =>
            "Set per-node timeouts and implement a fallback path that returns a safe " +
            "default or escalates to a human rather than hanging.",
        _ => $"No reliability guidance found for '{concern}'."
    };
}
