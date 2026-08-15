using System.ComponentModel;
using Microsoft.Agents.AI;
using OpenAI;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsAIAgent(
        name: "PolicyAssistant",
        instructions: "You are an enterprise policy assistant. Use tools when you need grounded policy data. Do not invent policy text.",
        tools: [AIFunctionFactory.Create(GetPolicy)]);

AgentSession session = await agent.CreateSessionAsync();
AgentResponse response = await agent.RunAsync(
    "What policy constraint matters most before an agent can take production actions?",
    session);

Console.WriteLine(response.Text);

static string GetPolicy([Description("The enterprise policy area to retrieve.")] string section)
{
    return section.ToLowerInvariant() switch
    {
        "security" => "All production actions require approval and full audit logging.",
        "data" => "Sensitive data must be minimized, masked where possible, and access-controlled.",
        "support" => "Agents may draft responses but escalations must remain human-reviewed.",
        _ => "No matching policy section found."
    };
}
