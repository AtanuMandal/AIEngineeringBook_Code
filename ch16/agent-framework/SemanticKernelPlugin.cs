using System.ComponentModel;

namespace Chapter16.AgentFramework;

public sealed class SemanticKernelPlugin
{
    public string SummarizeForExecutive(
        [Description("Enterprise topic to summarize.")] string topic,
        [Description("Business unit or operating area.")] string audience)
    {
        return $"Executive summary for {audience}: prioritize governed retrieval, measurable latency SLOs, and policy-aligned response controls for {topic}.";
    }

    public string EnforceGroundingPolicy(
        [Description("Draft answer to validate.")] string candidateAnswer)
    {
        bool hasCitationCue = candidateAnswer.Contains("source", StringComparison.OrdinalIgnoreCase)
                              || candidateAnswer.Contains("document", StringComparison.OrdinalIgnoreCase)
                              || candidateAnswer.Contains("runbook", StringComparison.OrdinalIgnoreCase);

        return hasCitationCue
            ? "GroundingCheck=pass; rationale=Answer references supporting artifacts."
            : "GroundingCheck=warn; rationale=Answer should reference source artifacts before production use.";
    }

    public string BuildEscalationNote(
        [Description("Risk level such as low, medium, or high.")] string riskLevel,
        [Description("Short incident summary.")] string summary)
    {
        return $"EscalationNote: risk={riskLevel}; owner=on-call-platform; next_step=human-review; context={summary}";
    }
}
