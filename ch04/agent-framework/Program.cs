// Chapter 4 — Prompt Engineering Fundamentals
//
// Microsoft Agent Framework (.NET) example: persona design, instruction clarity,
// and role-shifting within a multi-turn session.
//
// Key ideas demonstrated:
//   - System instructions set the agent's persona and response constraints.
//   - Precise wording in instructions produces more consistent outputs.
//   - The same session can be guided toward different response styles by
//     adjusting the framing of follow-up messages (role prompting).

using Microsoft.Agents.AI;
using OpenAI;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

// System instructions are the primary lever for shaping agent behaviour.
// Think of them as the agent's standing operating procedures.
AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsAIAgent(
        name: "CodeReviewAdvisor",
        instructions: """
            You are a senior software engineer specialising in enterprise code reviews.
            When reviewing designs or answering technical questions:
            - Lead with the single most important finding or answer.
            - Follow with a concrete recommendation, not just a problem description.
            - Limit responses to three bullet points unless more detail is requested.
            - Use plain engineering language. Avoid marketing terms and vague advice.
            """);

AgentSession session = await agent.CreateSessionAsync();

// Turn 1 — Direct question: the persona keeps the answer tight and action-oriented.
Console.WriteLine("=== Turn 1: Direct Technical Question ===");
AgentResponse response = await agent.RunAsync(
    "What is the biggest risk of giving an AI agent unrestricted write access to a production database?",
    session);
Console.WriteLine(response.Text);

// Turn 2 — Role-shifted framing: asking the same agent to adjust its audience.
// This is prompt-level role prompting — no new agent needed.
Console.WriteLine("\n=== Turn 2: Role-Shifted for a Junior Audience ===");
response = await agent.RunAsync(
    "Re-explain that answer as if the reader is a junior developer who has never worked with AI systems before.",
    session);
Console.WriteLine(response.Text);

// Turn 3 — Template reuse: asking for a reusable checklist reinforces
// the prompt-template pattern — prompts as engineering artefacts.
Console.WriteLine("\n=== Turn 3: Prompt-Template Output ===");
response = await agent.RunAsync(
    "Turn your key points into a short pre-deployment checklist I can reuse for every agent release.",
    session);
Console.WriteLine(response.Text);
