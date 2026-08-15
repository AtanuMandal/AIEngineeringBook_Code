// Chapter 19 — Enterprise Research Agent (Hands-On Scaffold)
//
// Microsoft Agent Framework companion sample with dry-run fallback.

using System.ComponentModel;
using System.Text.Json;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var tenant = Environment.GetEnvironmentVariable("CH19_TENANT") ?? "tenant-finance";
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";
var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY");

Console.WriteLine($"Tenant: {tenant}");
Console.WriteLine($"Model : {model}");
Console.WriteLine();

if (string.IsNullOrWhiteSpace(apiKey))
{
    Console.WriteLine("OPENAI_API_KEY not set. Running Chapter 19 in dry-run mode.");
    Console.WriteLine(BuildResearchPlan(tenant, "enterprise research agent governance"));
    Console.WriteLine(AssessEvidenceConfidence(3, 0.62));
    Console.WriteLine(EmitAuditNote("Dry-run completed with deterministic sample artifacts."));
    return;
}

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsIChatClient()
    .AsAIAgent(
        name: "EnterpriseResearchOrchestrator",
        instructions: """
            You are an enterprise research orchestrator.
            Use BuildResearchPlan, AssessEvidenceConfidence, and EmitAuditNote.
            Keep outputs practical and implementation-oriented.
            """,
        tools:
        [
            AIFunctionFactory.Create(BuildResearchPlan),
            AIFunctionFactory.Create(AssessEvidenceConfidence),
            AIFunctionFactory.Create(EmitAuditNote),
        ]);

AgentSession session = await agent.CreateSessionAsync();
AgentResponse response = await agent.RunAsync(
    $"Create a rollout-ready research brief for tenant '{tenant}' with governance and reliability guardrails.",
    session);

Console.WriteLine("=== Agent Output ===");
Console.WriteLine(response.Text);

string BuildResearchPlan(
    [Description("Tenant identifier for policy and governance context.")] string tenantId,
    [Description("Primary research topic to investigate.")] string topic)
{
    var payload = new
    {
        tenant = tenantId,
        topic,
        steps = new[]
        {
            "Define scope and domain restrictions",
            "Collect multi-source evidence",
            "Rank confidence and identify gaps",
            "Render findings with citations",
        },
    };
    return JsonSerializer.Serialize(payload);
}

string AssessEvidenceConfidence(
    [Description("Number of citations retained after filtering.")] int citationCount,
    [Description("Top citation score from 0.0 to 1.0.")] double topScore)
{
    var status = citationCount >= 2 && topScore >= 0.35 ? "ready" : "insufficient_evidence";
    return $"confidence_status={status}; citations={citationCount}; top_score={topScore:F2}";
}

string EmitAuditNote(
    [Description("Operational or governance note to persist.")] string note)
{
    return $"audit_note={note}";
}
