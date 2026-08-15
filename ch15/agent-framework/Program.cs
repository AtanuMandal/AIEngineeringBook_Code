// Chapter 15 — Fine-Tuning and Enterprise Adaptation
//
// Microsoft Agent Framework sample:
// - decides when to use base model vs. tuned model route
// - keeps a dry-run path when OPENAI_API_KEY is missing
// - captures lightweight governance metadata

using System.ComponentModel;
using System.Text.Json;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var tunedModel = Environment.GetEnvironmentVariable("OPENAI_TUNED_MODEL_NAME") ?? "ft:enterprise:chapter15-demo";
var baseModel = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";
var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY");

var request = "Should we approve this exception to bypass legal review for a high-value contract?";
var route = RouteRequest(request);
Console.WriteLine("=== Adaptation Route ===");
Console.WriteLine(JsonSerializer.Serialize(route, new JsonSerializerOptions { WriteIndented = true }));
Console.WriteLine();

if (string.IsNullOrWhiteSpace(apiKey))
{
    Console.WriteLine("OPENAI_API_KEY is not set. Running in dry-run mode.");
    Console.WriteLine(BuildGovernanceSummary(route.SelectedModel, "dry-run"));
    return;
}

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(route.SelectedModel)
    .AsIChatClient()
    .AsAIAgent(
        name: "AdaptationAdvisor",
        instructions: """
            You are an enterprise AI adaptation assistant.
            Keep responses concise and policy-aware.
            Use BuildGovernanceSummary before final output.
            """,
        tools:
        [
            AIFunctionFactory.Create(BuildGovernanceSummary),
            AIFunctionFactory.Create(GetRollbackHint),
        ]);

AgentSession session = await agent.CreateSessionAsync();
AgentResponse response = await agent.RunAsync(request, session);

Console.WriteLine("=== AdaptationAdvisor Output ===");
Console.WriteLine(response.Text);

RouteDecision RouteRequest(string prompt)
{
    var p = prompt.ToLowerInvariant();
    bool highRisk = p.Contains("bypass") || p.Contains("legal") || p.Contains("incident");
    var selectedModel = highRisk ? tunedModel : baseModel;
    var reason = highRisk
        ? "High-risk enterprise request routed to tuned model."
        : "General request routed to base model.";
    return new RouteDecision(selectedModel, reason, highRisk ? "high" : "low");
}

string BuildGovernanceSummary(
    [Description("Model selected for this request.")] string modelName,
    [Description("Execution mode such as dry-run or live.")] string executionMode)
{
    return $"GovernanceSummary: model={modelName}; mode={executionMode}; checks=data-lineage, eval-gate, human-approval.";
}

string GetRollbackHint()
{
    return "RollbackHint: reroute to base model and disable tuned endpoint in model router config.";
}

public sealed record RouteDecision(string SelectedModel, string Reason, string RiskLevel);
