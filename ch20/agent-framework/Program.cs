// Chapter 20 — Enterprise readiness and release controls
//
// Microsoft Agent Framework sample:
// - evaluates release gates before agent execution
// - supports dry-run mode with no credentials
// - uses compact enterprise-focused tooling hooks

using System.ComponentModel;
using System.Text.Json;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var environment = Environment.GetEnvironmentVariable("DEPLOYMENT_STAGE") ?? "staging";
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";
var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY");

var metrics = new Dictionary<string, double>
{
    ["regression_rate"] = 0.03,
    ["high_severity_findings"] = 0,
    ["daily_cost_usd"] = 194.2,
};

var gateResults = EvaluateGates(metrics);
var requiredFailures = gateResults.Count(g => g.Required && !g.Passed);
var score = gateResults.Sum(g => g.Passed ? g.Weight : 0) / gateResults.Sum(g => g.Weight);
var decision = requiredFailures > 0 ? "no_go" : score >= 0.85 ? "go" : score >= 0.70 ? "conditional_go" : "no_go";

Console.WriteLine("=== Chapter 20 Readiness ===");
Console.WriteLine(JsonSerializer.Serialize(new
{
    Environment = environment,
    Score = Math.Round(score, 4),
    RequiredFailures = requiredFailures,
    Decision = decision,
    Gates = gateResults,
}, new JsonSerializerOptions { WriteIndented = true }));
Console.WriteLine();

if (decision == "no_go")
{
    Console.WriteLine("Release blocked by readiness policy.");
    return;
}

if (string.IsNullOrWhiteSpace(apiKey))
{
    Console.WriteLine("OPENAI_API_KEY is not set. Running in dry-run mode.");
    Console.WriteLine(GenerateReleaseRecommendation(environment, decision));
    return;
}

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsIChatClient()
    .AsAIAgent(
        name: "ReadinessAdvisor",
        instructions: "You are an enterprise release advisor. Use tools and keep responses concise.",
        tools:
        [
            AIFunctionFactory.Create(GenerateReleaseRecommendation),
            AIFunctionFactory.Create(RecordDecision),
        ]);

AgentSession session = await agent.CreateSessionAsync();
AgentResponse response = await agent.RunAsync($"Provide the final release recommendation for {environment} with decision {decision}.", session);

Console.WriteLine("=== ReadinessAdvisor Output ===");
Console.WriteLine(response.Text);

List<GateResult> EvaluateGates(IReadOnlyDictionary<string, double> observed) =>
[
    new GateResult("eval_regression", "regression_rate", "<=", 0.05, observed["regression_rate"], observed["regression_rate"] <= 0.05, true, 0.35),
    new GateResult("security_injection_scan", "high_severity_findings", "<=", 0, observed["high_severity_findings"], observed["high_severity_findings"] <= 0, true, 0.30),
    new GateResult("cost_budget", "daily_cost_usd", "<=", 250.0, observed["daily_cost_usd"], observed["daily_cost_usd"] <= 250.0, true, 0.20),
    new GateResult("ops_health", "synthetic_pass_rate", ">=", 0.99, 0.995, 0.995 >= 0.99, false, 0.15),
];

string GenerateReleaseRecommendation(
    [Description("Deployment environment")] string stage,
    [Description("Readiness decision")] string releaseDecision)
{
    return $"Recommendation: stage={stage}; decision={releaseDecision}; action={(releaseDecision == "go" ? "promote" : "promote_with_approver")}; monitor=30m";
}

string RecordDecision([Description("Short decision note")] string note)
{
    return $"DecisionRecorded: {DateTimeOffset.UtcNow:O} {note}";
}

public sealed record GateResult(
    string GateId,
    string Metric,
    string Operator,
    double Target,
    double Observed,
    bool Passed,
    bool Required,
    double Weight);
