// Chapter 10 — AI System Design Patterns
//
// Microsoft Agent Framework example: enterprise assistant pattern.
//
// Key ideas demonstrated:
//   - The assistant always retrieves the user profile first.
//   - Every interaction is logged through a tool.
//   - Ticketing and escalation are available for operational workflows.
//   - The four turns cover knowledge lookup, troubleshooting, escalation, and summary.

using System.ComponentModel;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

List<string> interactionLog = [];

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsAIAgent(
        name: "EnterpriseAssistant",
        instructions: """
            You are EnterpriseAssistant, an enterprise service assistant.
            Always call GetUserProfile first on every turn.
            Always call LogInteraction before your final answer.
            Use SearchKnowledgeBase for grounded answers, CreateSupportTicket for issues,
            and EscalateToHuman when confidence is low or the user is upset.
            Keep responses concise and operationally safe.
            """,
        tools:
        [
            AIFunctionFactory.Create(GetUserProfile),
            AIFunctionFactory.Create(SearchKnowledgeBase),
            AIFunctionFactory.Create(CreateSupportTicket),
            AIFunctionFactory.Create(EscalateToHuman),
            AIFunctionFactory.Create(LogInteraction),
        ]);

AgentSession session = await agent.CreateSessionAsync();

string[] turns =
[
    "User id u-2048 asks: What is our policy for resetting MFA devices?",
    "User id u-2048 reports: The SSO integration is failing after today's deployment.",
    "User id u-2048 says: I have complained twice and nobody is helping me. Escalate this.",
    "User id u-2048 asks: Summarize what you did for me today.",
];

foreach (string turn in turns)
{
    Console.WriteLine($"User : {turn}");
    AgentResponse response = await agent.RunAsync(turn, session);
    Console.WriteLine($"Agent: {response.Text}");
    Console.WriteLine();
}

string GetUserProfile(
    [Description("The user identifier for the current request.")] string userId)
{
    return $$"""{"user_id":"{{userId}}","name":"Avery Cole","department":"Finance Operations","tier":"enterprise"}""";
}

string SearchKnowledgeBase(
    [Description("The support or product topic to look up.")] string query)
{
    if (query.Contains("MFA", StringComparison.OrdinalIgnoreCase))
        return "KB-201: Users must verify identity before an administrator resets an MFA device.";

    if (query.Contains("SSO", StringComparison.OrdinalIgnoreCase))
        return "KB-412: Post-deployment SSO failures often require certificate validation, redirect URI review, and log inspection.";

    return "KB-000: No exact match found.";
}

string CreateSupportTicket(
    [Description("The issue summary that should be turned into a support ticket.")] string issue)
{
    return $"TicketCreated: id=tic-7731, summary={issue}";
}

string EscalateToHuman(
    [Description("The reason for escalation.")] string reason)
{
    return $"EscalationCreated: queue=human-support, case=esc-118, reason={reason}";
}

string LogInteraction(
    [Description("A short log entry describing what the assistant did.")] string entry)
{
    interactionLog.Add(entry);
    return $"InteractionLogged: count={interactionLog.Count}";
}

