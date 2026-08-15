// Chapter 14 — Deploying Agentic Systems
//
// Microsoft Agent Framework example focused on production transition:
//   - deployment metadata captured as first-class runtime context
//   - readiness checks executed before "serving"
//   - dry-run mode for environments without model credentials

using System.ComponentModel;
using System.Text.Json;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var deploymentStage = Environment.GetEnvironmentVariable("DEPLOYMENT_STAGE") ?? "dev";
var buildSha = Environment.GetEnvironmentVariable("BUILD_SHA") ?? "local";
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";
var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY");

var readiness = EvaluateReadiness(deploymentStage, apiKey);
Console.WriteLine("=== Readiness Report ===");
Console.WriteLine(JsonSerializer.Serialize(readiness, new JsonSerializerOptions { WriteIndented = true }));
Console.WriteLine();

if (!readiness.Ready)
{
    Console.WriteLine("Service is not ready for live traffic. Resolve readiness gates first.");
    return;
}

if (string.IsNullOrWhiteSpace(apiKey))
{
    Console.WriteLine("OPENAI_API_KEY is not set. Running deployment workflow in dry-run mode.");
    Console.WriteLine(GenerateReleasePlan(deploymentStage));
    Console.WriteLine(BuildRollbackChecklist("ghcr.io/example/ch14-agent-service:stable"));
    return;
}

AIAgent releaseAgent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsIChatClient()
    .AsAIAgent(
        name: "DeploymentAdvisor",
        instructions: """
            You are an operations-focused agent for enterprise rollouts.
            Use GenerateReleasePlan, BuildRollbackChecklist, and RecordOperationalDecision.
            Keep outputs actionable and concise.
            """,
        tools:
        [
            AIFunctionFactory.Create(GenerateReleasePlan),
            AIFunctionFactory.Create(BuildRollbackChecklist),
            AIFunctionFactory.Create(RecordOperationalDecision),
        ]);

AgentSession session = await releaseAgent.CreateSessionAsync();
AgentResponse response = await releaseAgent.RunAsync(
    $"Create a rollout recommendation for stage '{deploymentStage}' and build '{buildSha}'.",
    session);

Console.WriteLine("=== DeploymentAdvisor Output ===");
Console.WriteLine(response.Text);

ReadinessReport EvaluateReadiness(string stage, string? key)
{
    var checks = new List<GateCheck>
    {
        new("config-loaded", true, "Service stage and model configuration present."),
        new("runbook-linked", true, "Operational runbook attached to the release."),
        new("llm-credentials", stage == "dev" || !string.IsNullOrWhiteSpace(key),
            "API key required outside developer mode."),
    };

    return new ReadinessReport(
        Stage: stage,
        Ready: checks.All(c => c.Passed),
        CheckedAtUtc: DateTime.UtcNow,
        Checks: checks);
}

string GenerateReleasePlan(
    [Description("Deployment stage such as dev, staging, or production.")] string stage)
{
    return $"ReleasePlan: stage={stage}; strategy=canary; gate=/readyz; promotion=20min if error-rate <2%.";
}

string BuildRollbackChecklist(
    [Description("Last known stable image tag for rollback.")] string stableImageTag)
{
    return $"RollbackChecklist: 1) Set image={stableImageTag} 2) Verify /healthz and /readyz 3) Notify on-call channel.";
}

string RecordOperationalDecision(
    [Description("Decision text to capture for audit and postmortem context.")] string decision)
{
    return $"DecisionRecorded: {decision}";
}

public sealed record GateCheck(string Name, bool Passed, string Detail);

public sealed record ReadinessReport(
    string Stage,
    bool Ready,
    DateTime CheckedAtUtc,
    IReadOnlyList<GateCheck> Checks);
