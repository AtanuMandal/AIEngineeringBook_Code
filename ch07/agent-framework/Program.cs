// Chapter 7 — Tool Calling and External Integrations
//
// Microsoft Agent Framework example: secure tool orchestration with validation,
// audit logging, retry logic, and graceful error handling.
//
// Key ideas demonstrated:
//   - The ToolOrchestrator agent is instructed to validate before acting.
//   - QueryDatabase performs bounded retries for transient failures.
//   - Tool failures return structured ERROR strings that the agent must handle.
//   - The three conversation turns encourage a search -> query -> notify chain.

using System.ComponentModel;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

int transientDbFailures = 0;

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsAIAgent(
        name: "ToolOrchestrator",
        instructions: """
            You are ToolOrchestrator, an enterprise operations assistant.
            Always call ValidateRequest before using any other tool.
            Prefer secure tool chains: SearchDocuments -> QueryDatabase -> SendNotification.
            Treat any tool output that starts with ERROR: as a failed tool call.
            Never fabricate missing data, and mention audit logging in your answer.
            Keep responses concise and operationally safe.
            """,
        tools:
        [
            AIFunctionFactory.Create(SearchDocuments),
            AIFunctionFactory.Create(QueryDatabase),
            AIFunctionFactory.Create(SendNotification),
            AIFunctionFactory.Create(ValidateRequest),
        ]);

AgentSession session = await agent.CreateSessionAsync();

string[] turns =
[
    "Find documents about database failover readiness for customer Northwind.",
    "Use the relevant customer identifier to query the operations database for the current replication status.",
    "If the request is valid and the database status is healthy, send a notification to the SRE team with a short summary.",
];

foreach (string turn in turns)
{
    Console.WriteLine($"User : {turn}");
    AgentResponse response = await agent.RunAsync(turn, session);
    Console.WriteLine($"Agent: {response.Text}");
    Console.WriteLine();
}

string ValidateRequest(
    [Description("The user's requested action that must be validated.")] string request)
{
    Audit("ValidateRequest", request);
    if (request.Contains("delete production", StringComparison.OrdinalIgnoreCase))
        return "ERROR: Request blocked by policy. Destructive production actions require a separate approval workflow.";

    return "ValidationResult: approved_for_read_only_or_notification_workflow";
}

string SearchDocuments(
    [Description("The topic to search for in the document repository.")] string query)
{
    Audit("SearchDocuments", query);
    return query.Contains("Northwind", StringComparison.OrdinalIgnoreCase)
        ? "DocumentResult: customer_id=nw-442; replication playbook requires green status before notifications."
        : "DocumentResult: no matching document found.";
}

string QueryDatabase(
    [Description("The database key or customer identifier to query.")] string identifier)
{
    Audit("QueryDatabase", identifier);

    for (int attempt = 1; attempt <= 3; attempt++)
    {
        if (identifier.Contains("nw-442", StringComparison.OrdinalIgnoreCase) && transientDbFailures < 1)
        {
            transientDbFailures++;
            Audit("QueryDatabase", $"Transient failure on attempt {attempt} for {identifier}");
            continue;
        }

        if (identifier.Contains("nw-442", StringComparison.OrdinalIgnoreCase))
            return """DatabaseResult: {"customer":"Northwind","replication_status":"green","last_check":"2025-01-15T09:00:00Z"}""";

        return "ERROR: Database lookup failed because the identifier was not recognized.";
    }

    return "ERROR: QueryDatabase exhausted 3 retries without a successful response.";
}

string SendNotification(
    [Description("The team or recipient that should receive the notification.")] string recipient,
    [Description("The message content to send.")] string message)
{
    Audit("SendNotification", $"{recipient} | {message}");
    if (string.IsNullOrWhiteSpace(recipient))
        return "ERROR: Notification recipient was empty.";

    return $"NotificationResult: sent to {recipient}. AuditLogId=notify-2048";
}

void Audit(string toolName, string detail)
{
    Console.WriteLine($"[audit] {DateTime.UtcNow:O} {toolName} -> {detail}");
}

