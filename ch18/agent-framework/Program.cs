// Chapter 18 — Hands-on Enterprise Assistant Build
//
// Microsoft Agent Framework companion:
// - policy-gated tool recommendations
// - release/rollback operational hooks
// - dry-run behavior when OPENAI_API_KEY is absent

using System.ComponentModel;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";
var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY");
var tenant = "contoso-finance";

Dictionary<string, HashSet<string>> toolPolicy = new(StringComparer.OrdinalIgnoreCase)
{
    ["contoso-finance"] = new(StringComparer.OrdinalIgnoreCase) { "search_kb", "fetch_policy_excerpt" },
    ["fabrikam-support"] = new(StringComparer.OrdinalIgnoreCase) { "search_kb", "fetch_policy_excerpt", "create_service_ticket" },
};

if (string.IsNullOrWhiteSpace(apiKey))
{
    Console.WriteLine("OPENAI_API_KEY is not set. Running Chapter 18 sample in dry-run mode.");
    Console.WriteLine(GetRuntimeContext());
    Console.WriteLine(AuthorizeTool(tenant, "create_service_ticket"));
    Console.WriteLine(BuildReleaseHint("staging", 0.012));
    return;
}

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsIChatClient()
    .AsAIAgent(
        name: "EnterpriseAssistantCoordinator",
        instructions: """
            You are an enterprise assistant coordinator.
            Before recommending action, call AuthorizeTool and BuildReleaseHint.
            Keep outputs concise and operationally safe.
            """,
        tools:
        [
            AIFunctionFactory.Create(GetRuntimeContext),
            AIFunctionFactory.Create(AuthorizeTool),
            AIFunctionFactory.Create(BuildReleaseHint),
            AIFunctionFactory.Create(BuildRollbackHint),
        ]);

AgentSession session = await agent.CreateSessionAsync();
AgentResponse response = await agent.RunAsync(
    "Plan next actions for unresolved invoice exceptions while respecting tenant policy.",
    session);

Console.WriteLine("=== EnterpriseAssistantCoordinator Output ===");
Console.WriteLine(response.Text);

string GetRuntimeContext()
{
    return $$"""{"tenant":"{{tenant}}","mode":"chapter18-enterprise-assistant"}""";
}

string AuthorizeTool(
    [Description("Tenant id requesting tool usage.")] string tenantId,
    [Description("Tool id, for example search_kb or create_service_ticket.")] string toolName)
{
    bool allowed = toolPolicy.TryGetValue(tenantId, out HashSet<string>? tools) && tools.Contains(toolName);
    return allowed
        ? $"ToolAllowed: tenant={tenantId} tool={toolName}"
        : $"ToolDenied: tenant={tenantId} tool={toolName}; escalation=tenant-admin";
}

string BuildReleaseHint(
    [Description("Current release ring name (dev/staging/prod).")]
    string ring,
    [Description("Observed error rate as decimal, e.g. 0.012.")]
    double errorRate)
{
    if (errorRate > 0.03)
    {
        return $"PromotionHold: ring={ring}; reason=error-rate; action=investigate";
    }

    return ring switch
    {
        "dev" => "PromotionReady: dev->staging",
        "staging" => "PromotionReady: staging->prod",
        _ => "PromotionNotNeeded: already prod",
    };
}

string BuildRollbackHint(
    [Description("Service name under incident response.")] string service,
    [Description("Stable version tag for rollback.")] string stableVersion)
{
    return $"RollbackPlan: service={service}; stable={stableVersion}; checks=healthz,readyz,error-rate";
}
