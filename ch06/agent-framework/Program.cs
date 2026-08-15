// Chapter 6 — Context Engineering and Memory
//
// Microsoft Agent Framework (.NET) example: RAG-style context injection
// and multi-turn session state management.
//
// Key ideas demonstrated:
//   - The RetrieveKnowledge tool models a retrieval layer. Before answering,
//     the agent fetches relevant content and grounds its response in it.
//   - A single AgentSession maintains full conversation history across turns.
//     The framework handles context accumulation automatically.
//   - Turn 3 asks for a summary of what was discussed, exercising the agent's
//     use of its own accumulated session context — no external memory needed.

using System.ComponentModel;
using Microsoft.Agents.AI;
using OpenAI;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsAIAgent(
        name: "KnowledgeAssistant",
        instructions: """
            You are an enterprise knowledge assistant.
            Always call RetrieveKnowledge before answering any technical question.
            Cite the knowledge-base source key in your answer so users can verify.
            If retrieved content does not cover the question, say so clearly.
            Keep answers concise — three bullet points or fewer.
            """,
        tools: [AIFunctionFactory.Create(RetrieveKnowledge)]);

// The session persists conversation history automatically.
// Every subsequent RunAsync call adds to the growing context window.
AgentSession session = await agent.CreateSessionAsync();

string[] questions =
[
    "What are the memory design guidelines for enterprise AI agents?",
    "How should I handle context window limits in practice?",
    "Based on what we just discussed, what are the two most important principles to remember?",
];

foreach (string question in questions)
{
    Console.WriteLine($"User : {question}");
    AgentResponse response = await agent.RunAsync(question, session);
    Console.WriteLine($"Agent: {response.Text}");
    Console.WriteLine();
}

// ── Retrieval tool ────────────────────────────────────────────────────────────
// In production this would call a vector database or search index.
// The keyword matching here is intentionally simple to keep the example readable.

static string RetrieveKnowledge(
    [Description("The topic or question to look up in the knowledge base.")] string query)
{
    var knowledgeBase = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
    {
        ["memory"] =
            "[arch-002] Use short-term memory for session state and long-term memory for " +
            "user preferences. Keep volatile state separate from durable state.",

        ["context window"] =
            "[arch-001] Keep the active context under 50% of the model's maximum to leave " +
            "headroom for tool outputs. Summarise or evict old messages when approaching the limit.",

        ["rag"] =
            "[arch-004] Retrieve the top 3 to 5 relevant documents before each LLM call. " +
            "Always cite the source so users can verify the answer.",

        ["embeddings"] =
            "[arch-003] Refresh embeddings whenever source documents change. " +
            "Stale embeddings produce poor retrieval results and silent hallucinations.",

        ["session"] =
            "[ops-002] Store session state server-side and reference it by a session ID. " +
            "Never pass the full history payload on every request — use the session reference instead.",

        ["rate limit"] =
            "[ops-001] Apply rate limiting per user and per agent to prevent cost overruns " +
            "during peak load or runaway agent loops.",
    };

    foreach (var (keyword, content) in knowledgeBase)
    {
        if (query.Contains(keyword, StringComparison.OrdinalIgnoreCase))
            return content;
    }

    return "No matching content found in the knowledge base for this query.";
}
