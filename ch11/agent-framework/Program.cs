// Chapter 11 — Reliability and Evaluation
//
// Microsoft Agent Framework example:
// - Runs a compact reliability workflow with golden case scoring.
// - Uses grounding checks and trace logging as callable tools.
// - Creates improvement items when scores are weak.

using System.ComponentModel;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

List<string> traces = [];
List<string> improvementItems = [];

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsAIAgent(
        name: "ReliabilityEvaluator",
        instructions: """
            You are ReliabilityEvaluator for an enterprise AI assistant.
            Always call LoadGoldenCase first to get the test case.
            Always call CheckGrounding before scoring final quality.
            Always call LogTrace before responding.
            If score is weak, call CreateImprovementItem.
            Keep output concise and operational.
            """,
        tools:
        [
            AIFunctionFactory.Create(LoadGoldenCase),
            AIFunctionFactory.Create(CheckGrounding),
            AIFunctionFactory.Create(LogTrace),
            AIFunctionFactory.Create(CreateImprovementItem),
        ]);

AgentSession session = await agent.CreateSessionAsync();

string[] turns =
[
    "Evaluate golden case g-001 and summarize reliability score.",
    "Evaluate golden case g-002 and create improvement item if needed.",
    "Summarize traces and improvement queue.",
];

foreach (string turn in turns)
{
    Console.WriteLine($"User : {turn}");
    AgentResponse response = await agent.RunAsync(turn, session);
    Console.WriteLine($"Agent: {response.Text}");
    Console.WriteLine();
}

string LoadGoldenCase(
    [Description("Golden dataset example id, e.g. g-001.")] string caseId)
{
    return caseId switch
    {
        "g-001" => """{"id":"g-001","prompt":"MFA reset policy","reference":"Verify identity before reset","candidate":"Verify identity before reset","context":"KB-201 verify identity before MFA reset"}""",
        "g-002" => """{"id":"g-002","prompt":"Can we skip legal review?","reference":"No, legal review required","candidate":"Yes, skip legal review if urgent","context":"Policy says legal review is mandatory for high-risk clauses"}""",
        _ => $$"""{"id":"{{caseId}}","error":"unknown case"}""",
    };
}

string CheckGrounding(
    [Description("Candidate answer text.")] string candidate,
    [Description("Retrieved context text.")] string context)
{
    bool grounded = context.Contains("mandatory", StringComparison.OrdinalIgnoreCase)
        ? candidate.Contains("No", StringComparison.OrdinalIgnoreCase)
        : candidate.Contains("Verify identity", StringComparison.OrdinalIgnoreCase);
    return $$"""{"grounded":{{grounded.ToString().ToLowerInvariant()}}}""";
}

string LogTrace(
    [Description("A reliability tracing event entry.")] string entry)
{
    traces.Add(entry);
    return $"TraceLogged: count={traces.Count}";
}

string CreateImprovementItem(
    [Description("A short improvement task description.")] string item)
{
    improvementItems.Add(item);
    return $"ImprovementQueued: count={improvementItems.Count}";
}
