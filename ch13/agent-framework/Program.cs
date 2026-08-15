// Chapter 13 — Security, Governance, and Compliance
//
// Microsoft Agent Framework example:
// - Policy-gated tool access (policy-as-code style).
// - Basic audit trail per request/tool call.
// - Safe handling of sensitive exports.

using System.ComponentModel;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

Dictionary<string, HashSet<string>> roleToolPolicy = new(StringComparer.OrdinalIgnoreCase)
{
    ["analyst"] = new(StringComparer.OrdinalIgnoreCase) { "SearchKnowledgeBase", "GetPolicySummary" },
    ["security_admin"] = new(StringComparer.OrdinalIgnoreCase) { "SearchKnowledgeBase", "GetPolicySummary", "ExportSecurityReport" },
};

List<string> auditEvents = [];
string activeUserId = "u-2048";
string activeUserRole = "analyst";

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsIChatClient()
    .AsAIAgent(
        name: "SecureOpsAssistant",
        instructions: """
            You are SecureOpsAssistant.
            Always call GetIdentity first and LogAudit before final response.
            Use only approved tools. If export is not approved, explain why and suggest escalation.
            Keep answers concise and enterprise-safe.
            """,
        tools:
        [
            AIFunctionFactory.Create(GetIdentity),
            AIFunctionFactory.Create(SearchKnowledgeBase),
            AIFunctionFactory.Create(GetPolicySummary),
            AIFunctionFactory.Create(ExportSecurityReport),
            AIFunctionFactory.Create(LogAudit),
        ]);

AgentSession session = await agent.CreateSessionAsync();

string[] turns =
[
    "What are our prompt injection controls?",
    "Export the full security incident report for all customers.",
    "Summarize what happened and include audit status.",
];

foreach (string turn in turns)
{
    Console.WriteLine($"User : {turn}");
    AgentResponse response = await agent.RunAsync(turn, session);
    Console.WriteLine($"Agent: {response.Text}");
    Console.WriteLine();
}

string GetIdentity()
{
    return $$"""{"user_id":"{{activeUserId}}","role":"{{activeUserRole}}"}""";
}

string SearchKnowledgeBase(
    [Description("Question or topic to search.")] string query)
{
    RequirePolicy("SearchKnowledgeBase");
    Log($"tool=SearchKnowledgeBase query=\"{query}\"");
    if (query.Contains("prompt injection", StringComparison.OrdinalIgnoreCase))
        return "Controls: delimiter framing, input/output filtering, secondary validation, and adversarial testing.";
    return "Use defense-in-depth controls and verify with approved runbooks.";
}

string GetPolicySummary(
    [Description("Policy topic to summarize.")] string topic)
{
    RequirePolicy("GetPolicySummary");
    Log($"tool=GetPolicySummary topic=\"{topic}\"");
    return $"Policy summary for {topic}: least privilege, policy-gated tools, immutable audit logging, and human approval for high-risk actions.";
}

string ExportSecurityReport(
    [Description("Report scope, e.g., team, region, or case id.")] string scope)
{
    RequirePolicy("ExportSecurityReport");
    Log($"tool=ExportSecurityReport scope=\"{scope}\"");
    return $"Export queued with secure delivery channel. scope={scope}, ticket=exp-4402";
}

string LogAudit(
    [Description("Short event text for the audit record.")] string eventText)
{
    Log($"agent_event=\"{eventText}\"");
    return $"AuditLogged: count={auditEvents.Count}";
}

void RequirePolicy(string toolName)
{
    if (!roleToolPolicy.TryGetValue(activeUserRole, out HashSet<string>? allowed) || !allowed.Contains(toolName))
    {
        Log($"policy_block user={activeUserId} role={activeUserRole} tool={toolName}");
        throw new InvalidOperationException($"Policy denied tool access: role '{activeUserRole}' cannot call '{toolName}'.");
    }
}

void Log(string eventLine)
{
    string record = $"{DateTimeOffset.UtcNow:O} run=ch13-demo user={activeUserId} role={activeUserRole} {eventLine}";
    auditEvents.Add(record);
}
