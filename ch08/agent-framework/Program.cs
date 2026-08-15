// Chapter 8 — Planning, Reasoning, and Reflection
//
// Microsoft Agent Framework example: deliberate planning across multiple turns.
//
// Key ideas demonstrated:
//   - PlanningAdvisor uses tools that return structured planning advice.
//   - The conversation progresses from decomposition to evaluation to refinement.
//   - A budget constraint is introduced in turn 3, forcing plan revision.

using System.ComponentModel;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;
using OpenAI.Chat;

var apiKey = Environment.GetEnvironmentVariable("OPENAI_API_KEY")
    ?? throw new InvalidOperationException("OPENAI_API_KEY is not set.");
var model = Environment.GetEnvironmentVariable("OPENAI_CHAT_MODEL_NAME") ?? "gpt-4.1-mini";

AIAgent agent = new OpenAIClient(apiKey)
    .GetChatClient(model)
    .AsAIAgent(
        name: "PlanningAdvisor",
        instructions: """
            You are PlanningAdvisor, a deliberate enterprise planning agent.
            Use tools to decompose goals, evaluate plan quality, estimate cost, and refine plans.
            Keep answers structured, grounded, and practical for engineering leadership.
            """,
        tools:
        [
            AIFunctionFactory.Create(DecomposeGoal),
            AIFunctionFactory.Create(EvaluatePlan),
            AIFunctionFactory.Create(RefinePlan),
            AIFunctionFactory.Create(EstimateCost),
        ]);

AgentSession session = await agent.CreateSessionAsync();

string[] turns =
[
    "Decompose this goal: launch an internal AI assistant for policy and support workflows across three business units.",
    "Evaluate the quality of the proposed plan and estimate the likely cost profile.",
    "Refine the plan assuming the first-year budget cannot exceed $250,000.",
];

foreach (string turn in turns)
{
    Console.WriteLine($"User : {turn}");
    AgentResponse response = await agent.RunAsync(turn, session);
    Console.WriteLine($"Agent: {response.Text}");
    Console.WriteLine();
}

string DecomposeGoal(
    [Description("The business or engineering goal to break into phases.")] string goal)
{
    return $$"""
        {
          "goal": "{{goal}}",
          "phases": [
            "Assess stakeholders, data sources, and governance requirements",
            "Pilot the assistant with one business unit and a constrained use case",
            "Add monitoring, human escalation, and cost controls",
            "Expand to additional business units after measurable pilot success"
          ]
        }
        """;
}

string EvaluatePlan(
    [Description("The plan or goal to evaluate for quality, risks, and completeness.")] string plan)
{
    return $$"""
        {
          "strengths": ["Sequenced rollout", "Governance appears early", "Pilot-first delivery"],
          "risks": ["Cross-business-unit scope may expand too fast", "Knowledge quality could vary by unit"],
          "quality_score": 8,
          "recommendation": "Add explicit success metrics and ownership for each rollout phase."
        }
        """;
}

string EstimateCost(
    [Description("The plan or program to estimate financially.")] string plan)
{
    return """
        {
          "estimated_cost_band": "$220,000-$340,000",
          "largest_cost_drivers": ["knowledge preparation", "integration engineering", "monitoring and support"],
          "cost_risk": "medium"
        }
        """;
}

string RefinePlan(
    [Description("The existing plan that needs refinement.")] string plan,
    [Description("The new constraint that must be respected.")] string constraint)
{
    return $$"""
        {
          "constraint": "{{constraint}}",
          "refinements": [
            "Reduce the initial rollout to one business unit instead of three",
            "Prioritize FAQ and policy retrieval before workflow automation",
            "Delay advanced integrations until post-pilot value is proven",
            "Use fixed monthly usage caps and phased staffing"
          ],
          "expected_tradeoff": "Lower coverage in year one, but better budget control and safer adoption."
        }
        """;
}

