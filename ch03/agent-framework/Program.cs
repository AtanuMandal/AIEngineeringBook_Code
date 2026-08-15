using System.Text.Json;
using System.Text.Json.Serialization;
using Microsoft.Agents.AI;
using OpenAI;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsAIAgent(
        name: "StructuredClassifier",
        instructions: """
            Classify engineering requests.
            Always return valid JSON with keys category, urgency, and explanation.
            """);

AgentSession session = await agent.CreateSessionAsync();
AgentResponse response = await agent.RunAsync(
    "A customer cannot complete checkout after our latest release. Classify this request.",
    session);

Classification? parsed = JsonSerializer.Deserialize<Classification>(response.Text);
if (parsed is null)
{
    throw new InvalidOperationException("The agent did not return a valid JSON classification.");
}

Console.WriteLine(JsonSerializer.Serialize(parsed, new JsonSerializerOptions { WriteIndented = true }));

internal sealed class Classification
{
    [JsonPropertyName("category")]
    public string Category { get; set; } = string.Empty;

    [JsonPropertyName("urgency")]
    public string Urgency { get; set; } = string.Empty;

    [JsonPropertyName("explanation")]
    public string Explanation { get; set; } = string.Empty;
}
