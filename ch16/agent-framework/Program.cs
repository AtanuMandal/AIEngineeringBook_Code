// Chapter 16 — Enterprise Retrieval and Agent Orchestration
//
// Microsoft Agent Framework example:
// - Uses SemanticKernelPlugin and Azure Search adapter style utilities.
// - Falls back to deterministic dry-run behavior when credentials are absent.

using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;
using System.Text.Json;
using Chapter16.AgentFramework;

var plugin = new SemanticKernelPlugin();
var search = new SKWithAzureAISearch();

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

Console.WriteLine("=== Retrieval Adapter Mode ===");
Console.WriteLine(search.DescribeMode());
Console.WriteLine();

if (string.IsNullOrWhiteSpace(apiKey))
{
    Console.WriteLine("OPENAI_API_KEY is not set. Running Chapter 16 sample in dry-run mode.");

    string query = "How should we improve governance in hybrid retrieval pipelines?";
    IReadOnlyList<SearchDocument> docs = search.Retrieve(query, 3);
    string grounded = search.BuildGroundedAnswer(query);
    string policy = plugin.EnforceGroundingPolicy(grounded);
    string summary = plugin.SummarizeForExecutive("hybrid retrieval governance", "risk committee");

    Console.WriteLine("--- Retrieved Documents ---");
    Console.WriteLine(JsonSerializer.Serialize(docs, new JsonSerializerOptions { WriteIndented = true }));
    Console.WriteLine("--- Grounded Answer ---");
    Console.WriteLine(grounded);
    Console.WriteLine("--- Grounding Policy ---");
    Console.WriteLine(policy);
    Console.WriteLine("--- Executive Summary ---");
    Console.WriteLine(summary);
    return;
}

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsIChatClient()
    .AsAIAgent(
        name: "EnterpriseRagOrchestrator",
        instructions: """
            You are an enterprise retrieval assistant.
            Always retrieve evidence first, then provide a grounded response, and run grounding policy checks.
            Keep answers concise and production-safe.
            """,
        tools:
        [
            AIFunctionFactory.Create(search.DescribeMode),
            AIFunctionFactory.Create(search.Retrieve),
            AIFunctionFactory.Create(search.BuildGroundedAnswer),
            AIFunctionFactory.Create(plugin.SummarizeForExecutive),
            AIFunctionFactory.Create(plugin.EnforceGroundingPolicy),
            AIFunctionFactory.Create(plugin.BuildEscalationNote),
        ]);

AgentSession session = await agent.CreateSessionAsync();
AgentResponse response = await agent.RunAsync(
    "Prepare a governance-focused recommendation for deploying hybrid retrieval in a regulated enterprise.",
    session);

Console.WriteLine("=== EnterpriseRagOrchestrator Output ===");
Console.WriteLine(response.Text);
