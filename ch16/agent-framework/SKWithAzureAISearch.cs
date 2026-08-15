using System.ComponentModel;

namespace Chapter16.AgentFramework;

public sealed record SearchDocument(string Id, string Title, string Excerpt, string Source);

public sealed class SKWithAzureAISearch
{
    private readonly string? endpoint;
    private readonly string? apiKey;
    private readonly string? indexName;

    private readonly List<SearchDocument> mockDocuments =
    [
        new("kb-101", "Hybrid Retrieval Policy", "Use lexical + semantic retrieval and keep policy checks in the generation path.", "policy/hybrid-retrieval"),
        new("kb-204", "Incident Runbook", "Incident runbooks must capture owner, SLA, rollback, and communication plan.", "runbooks/incidents"),
        new("kb-309", "Data Residency", "EU customer data should remain in approved regional stores and audited pipelines.", "governance/data-residency"),
    ];

    public SKWithAzureAISearch()
    {
        endpoint = Environment.GetEnvironmentVariable("AZURE_SEARCH_ENDPOINT");
        apiKey = Environment.GetEnvironmentVariable("AZURE_SEARCH_KEY");
        indexName = Environment.GetEnvironmentVariable("AZURE_SEARCH_INDEX");
    }

    public string DescribeMode()
    {
        bool configured = !string.IsNullOrWhiteSpace(endpoint)
                          && !string.IsNullOrWhiteSpace(apiKey)
                          && !string.IsNullOrWhiteSpace(indexName);

        return configured
            ? $"retrieval_mode=configured endpoint={endpoint} index={indexName}"
            : "retrieval_mode=mock endpoint=not_set index=sample-index";
    }

    public IReadOnlyList<SearchDocument> Retrieve(
        [Description("Question or retrieval query text.")] string query,
        [Description("Number of results to return.")] int top = 3)
    {
        string[] terms = query.Split(' ', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
        var scored = mockDocuments
            .Select(d => new
            {
                Doc = d,
                Score = terms.Count(t => d.Title.Contains(t, StringComparison.OrdinalIgnoreCase)
                                         || d.Excerpt.Contains(t, StringComparison.OrdinalIgnoreCase))
            })
            .OrderByDescending(x => x.Score)
            .ThenBy(x => x.Doc.Id)
            .Take(Math.Max(1, top))
            .Select(x => x.Doc)
            .ToList();

        return scored;
    }

    public string BuildGroundedAnswer(
        [Description("User question for synthesis.")] string query)
    {
        IReadOnlyList<SearchDocument> docs = Retrieve(query, 2);
        string evidence = string.Join(" | ", docs.Select(d => $"{d.Title} ({d.Source})"));
        return $"Grounded answer: prioritize governed retrieval and traceable runbooks. Evidence: {evidence}.";
    }
}
