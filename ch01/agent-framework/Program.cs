using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsIChatClient()
    .AsAIAgent(
        name: "EnterpriseGuide",
        instructions: "You are an enterprise AI guide. Explain agentic AI in practical terms for software engineers. Keep answers concise and grounded.");

AgentSession session = await agent.CreateSessionAsync();
AgentResponse response = await agent.RunAsync(
    "What changes when a software team moves from prompt experiments to agentic systems?",
    session);

Console.WriteLine(response.Text);
