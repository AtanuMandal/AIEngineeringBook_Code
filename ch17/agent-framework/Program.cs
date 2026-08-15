// Chapter 17 — Multi-Agent Runtime and Enterprise Orchestration
//
// Microsoft Agent Framework example:
// - Control-plane style capability checks
// - Policy-aware collaboration decisions
// - Dry-run fallback when model credentials are absent

using System.ComponentModel;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";
var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY");

Dictionary<string, bool> capabilityApprovals = new(StringComparer.OrdinalIgnoreCase)
{
    ["knowledge.search"] = true,
    ["workflow.payment.release"] = false,
};

Dictionary<string, HashSet<string>> roleActionPolicy = new(StringComparer.OrdinalIgnoreCase)
{
    ["analyst"] = new(StringComparer.OrdinalIgnoreCase) { "create_plan", "summarize_risk" },
    ["finance_admin"] = new(StringComparer.OrdinalIgnoreCase) { "create_plan", "summarize_risk", "release_payment" },
};

string activeRole = "analyst";
string tenantId = "contoso-finance";

if (string.IsNullOrWhiteSpace(apiKey))
{
    Console.WriteLine("OPENAI_API_KEY is not set. Running Chapter 17 agent framework sample in dry-run mode.");
    Console.WriteLine(CheckCapability("knowledge.search"));
    Console.WriteLine(CheckCapability("workflow.payment.release"));
    Console.WriteLine(CheckActionPolicy(activeRole, "release_payment"));
    Console.WriteLine(BuildExecutionPlan("monthly close anomaly response"));
    return;
}

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsIChatClient()
    .AsAIAgent(
        name: "ControlPlaneCoordinator",
        instructions: """
            You are ControlPlaneCoordinator.
            Always check capability approval and action policy before proposing execution.
            If blocked, explain escalation path.
            Keep output concise and enterprise-oriented.
            """,
        tools:
        [
            AIFunctionFactory.Create(GetRuntimeContext),
            AIFunctionFactory.Create(CheckCapability),
            AIFunctionFactory.Create(CheckActionPolicy),
            AIFunctionFactory.Create(BuildExecutionPlan),
        ]);

AgentSession session = await agent.CreateSessionAsync();
AgentResponse response = await agent.RunAsync(
    "Plan how an analyst should handle high-risk disbursement anomalies with policy constraints.",
    session);

Console.WriteLine("=== ControlPlaneCoordinator Output ===");
Console.WriteLine(response.Text);

string GetRuntimeContext()
{
    return $$"""{"tenant_id":"{{tenantId}}","active_role":"{{activeRole}}","mode":"enterprise-control-plane"}""";
}

string CheckCapability(
    [Description("Capability id such as knowledge.search or workflow.payment.release.")] string capabilityId)
{
    bool approved = capabilityApprovals.TryGetValue(capabilityId, out bool value) && value;
    return approved
        ? $"CapabilityApproved: {capabilityId}"
        : $"CapabilityBlocked: {capabilityId}; escalation=capability-owner";
}

string CheckActionPolicy(
    [Description("Role name, e.g. analyst or finance_admin.")] string role,
    [Description("Action name, e.g. release_payment.")] string action)
{
    bool allowed = roleActionPolicy.TryGetValue(role, out HashSet<string>? actions) && actions.Contains(action);
    return allowed
        ? $"ActionAllowed: role={role} action={action}"
        : $"ActionDenied: role={role} action={action}; escalation=finance-approvers";
}

string BuildExecutionPlan(
    [Description("Objective text for the operational plan.")] string objective)
{
    return $"ExecutionPlan: objective=\"{objective}\"; steps=triage->policy-check->approval->execution->audit.";
}
