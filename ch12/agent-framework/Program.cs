// Chapter 12 — Performance Optimization and Cost Engineering
//
// Microsoft Agent Framework example: budget-aware model routing.

using System.ComponentModel;
using System.Globalization;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var defaultModel = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";
decimal maxBudgetUsd = decimal.Parse(
    Environment.GetEnvironmentVariable("CH12_MAX_BUDGET_USD") ?? "0.04",
    CultureInfo.InvariantCulture);
decimal spentUsd = 0m;

Dictionary<string, decimal> modelPricePer1K = new()
{
    ["gpt-4.1-nano"] = 0.0002m,
    ["gpt-4.1-mini"] = 0.0008m,
    ["gpt-4.1"] = 0.0060m,
};

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(defaultModel)
    .AsAIAgent(
        name: "CostAwareAssistant",
        instructions: """
            You are CostAwareAssistant.
            Always call GetRemainingBudget first.
            Call GetModelQuote before answering and then call ReserveSpend.
            Prefer low-cost models for simple asks and richer models only when needed.
            If ReserveSpend is denied, return a short budget warning and no long answer.
            Keep answers concise and practical.
            """,
        tools:
        [
            AIFunctionFactory.Create(EstimateTokenCount),
            AIFunctionFactory.Create(GetModelQuote),
            AIFunctionFactory.Create(GetRemainingBudget),
            AIFunctionFactory.Create(ReserveSpend),
        ]);

AgentSession session = await agent.CreateSessionAsync();

string[] turns =
[
    "Summarize token-optimization tactics for a chatbot FAQ.",
    "Provide deep analysis of architecture tradeoffs for model-routing in regulated enterprise settings.",
    "Give me a final checklist under the remaining budget.",
];

foreach (string turn in turns)
{
    Console.WriteLine($"User : {turn}");
    AgentResponse response = await agent.RunAsync(turn, session);
    Console.WriteLine($"Agent: {response.Text}");
    Console.WriteLine($"Budget: spent=${spentUsd:F4}, remaining=${maxBudgetUsd - spentUsd:F4}");
    Console.WriteLine();
}

int EstimateTokenCount(
    [Description("The draft prompt text to estimate.")] string text)
{
    return Math.Max(1, (int)Math.Round(text.Split(' ', StringSplitOptions.RemoveEmptyEntries).Length * 1.25));
}

string GetModelQuote(
    [Description("Task profile: low, medium, high, or free-form description.")] string taskProfile)
{
    string model = taskProfile.Contains("high", StringComparison.OrdinalIgnoreCase) ||
                   taskProfile.Contains("deep", StringComparison.OrdinalIgnoreCase) ||
                   taskProfile.Contains("analysis", StringComparison.OrdinalIgnoreCase)
        ? "gpt-4.1"
        : taskProfile.Contains("medium", StringComparison.OrdinalIgnoreCase)
            ? "gpt-4.1-mini"
            : "gpt-4.1-nano";

    decimal price = modelPricePer1K[model];
    return $$"""{"model":"{{model}}","price_per_1k_tokens_usd":{{price.ToString(CultureInfo.InvariantCulture)}}}""";
}

string GetRemainingBudget()
{
    decimal remaining = maxBudgetUsd - spentUsd;
    return $$"""{"max_budget_usd":{{maxBudgetUsd.ToString(CultureInfo.InvariantCulture)}},"spent_usd":{{spentUsd.ToString(CultureInfo.InvariantCulture)}},"remaining_usd":{{remaining.ToString(CultureInfo.InvariantCulture)}}}""";
}

string ReserveSpend(
    [Description("Model id selected for this step.")] string model,
    [Description("Estimated total tokens for this response.")] int estimatedTokens)
{
    if (!modelPricePer1K.TryGetValue(model, out decimal pricePer1K))
        return "Denied: unknown model.";

    decimal estimatedCost = (estimatedTokens / 1000m) * pricePer1K;
    decimal projected = spentUsd + estimatedCost;
    if (projected > maxBudgetUsd)
        return $"Denied: budget exceeded (projected=${projected:F4}, max=${maxBudgetUsd:F4}).";

    spentUsd = projected;
    return $"Approved: reserved=${estimatedCost:F6}, new_spent=${spentUsd:F4}.";
}

