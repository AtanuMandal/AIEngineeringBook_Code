// Chapter 9 — Multi-Agent Systems
//
// Microsoft Agent Framework example: orchestrating two agents with distinct roles.
//
// Key ideas demonstrated:
//   - ResearchAgent gathers evidence with retrieval-style tools.
//   - SynthesisAgent transforms the research output into a structured report.
//   - The program explicitly passes the first agent's output into the second.

using System.ComponentModel;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

AIAgent researchAgent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsAIAgent(
        name: "ResearchAgent",
        instructions: """
            You gather evidence for enterprise AI adoption questions.
            Use SearchPapers, GetStatistics, and FetchCaseStudy before answering.
            Return a concise evidence bundle.
            """,
        tools:
        [
            AIFunctionFactory.Create(SearchPapers),
            AIFunctionFactory.Create(GetStatistics),
            AIFunctionFactory.Create(FetchCaseStudy),
        ]);

AIAgent synthesisAgent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsAIAgent(
        name: "SynthesisAgent",
        instructions: """
            You synthesize evidence into executive-ready output.
            Use GenerateSummary, FormatReport, and AssessConfidence to produce the final response.
            Keep the final report practical and decision-oriented.
            """,
        tools:
        [
            AIFunctionFactory.Create(GenerateSummary),
            AIFunctionFactory.Create(FormatReport),
            AIFunctionFactory.Create(AssessConfidence),
        ]);

AgentSession researchSession = await researchAgent.CreateSessionAsync();
AgentResponse researchResponse = await researchAgent.RunAsync(
    "Gather evidence for how enterprises are using multi-agent systems in regulated industries.",
    researchSession);

Console.WriteLine("=== ResearchAgent Output ===");
Console.WriteLine(researchResponse.Text);
Console.WriteLine();

AgentSession synthesisSession = await synthesisAgent.CreateSessionAsync();
AgentResponse synthesisResponse = await synthesisAgent.RunAsync(
    $"Create a final report from this research bundle:\n{researchResponse.Text}",
    synthesisSession);

Console.WriteLine("=== SynthesisAgent Output ===");
Console.WriteLine(synthesisResponse.Text);

string SearchPapers(
    [Description("The research topic to search for in paper summaries.")] string topic)
{
    return $"PaperResults: Studies on {topic} highlight governance, role specialization, and auditability as common themes.";
}

string GetStatistics(
    [Description("The topic for which summary statistics are needed.")] string topic)
{
    return """Statistics: 62% of surveyed enterprises pilot agentic workflows in narrow domains first; 48% cite governance as the top blocker.""";
}

string FetchCaseStudy(
    [Description("The topic or industry for which a case study is needed.")] string topic)
{
    return """CaseStudy: A global bank used separate research, policy, and reporting agents to accelerate compliance analysis while keeping a human reviewer in the loop.""";
}

string GenerateSummary(
    [Description("The evidence bundle that should be summarized.")] string evidence)
{
    return $"Summary: {evidence}";
}

string FormatReport(
    [Description("The summary or draft content that should be formatted into a report.")] string summary)
{
    return $"FormattedReport:\n- Context\n- Evidence\n- Implications\n- Recommended next steps\n\n{summary}";
}

string AssessConfidence(
    [Description("The report content to assess for confidence.")] string report)
{
    return "ConfidenceAssessment: medium-high confidence because evidence includes papers, statistics, and a concrete case study.";
}

