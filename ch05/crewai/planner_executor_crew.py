"""
Chapter 5 — Architecture of Agentic Systems

CrewAI example: Planner → Executor → Reviewer crew.

Models the planner-executor-evaluator architectural pattern using three
discrete agent roles. Each agent has a single, well-defined responsibility,
which keeps the system maintainable and the outputs predictable.
"""

import os

from crewai import Agent, Crew, LLM, Process, Task


llm = LLM(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))

planner = Agent(
    role="Solution Planner",
    goal="Break down the engineering goal into a numbered, implementation-ready plan.",
    backstory=(
        "You are an enterprise architect who designs detailed plans before any code "
        "is written. Your plans are concrete, numbered, and leave no ambiguity for "
        "the team that will implement them."
    ),
    llm=llm,
    verbose=True,
)

executor = Agent(
    role="Implementation Lead",
    goal="Carry out each step of the plan and document what was built and why.",
    backstory=(
        "You follow plans precisely and document your implementation decisions. "
        "When a step is ambiguous you make the safest reasonable assumption and note it."
    ),
    llm=llm,
    verbose=True,
)

reviewer = Agent(
    role="Quality Reviewer",
    goal="Critically assess the implementation output and surface gaps or production risks.",
    backstory=(
        "You review completed work with a focus on production readiness. "
        "You flag missing steps, unclear assumptions, security gaps, and operational risks."
    ),
    llm=llm,
    verbose=True,
)

planning_task = Task(
    description=(
        "Create a step-by-step plan to implement a human-in-the-loop approval layer "
        "for an AI agent that sends emails on behalf of enterprise users.\n"
        "The plan must cover: intent detection, approval UX, audit logging, and fallback behaviour."
    ),
    expected_output="A numbered plan with 4 to 6 concrete, implementation-ready steps.",
    agent=planner,
)

execution_task = Task(
    description=(
        "Execute each step in the plan. For every step, describe what would be built "
        "and record any key implementation decisions or trade-offs."
    ),
    expected_output=(
        "An execution summary with one focused paragraph per step, "
        "noting decisions and assumptions."
    ),
    agent=executor,
)

review_task = Task(
    description=(
        "Review the execution summary for completeness and production readiness. "
        "Identify any gaps, missing edge cases, or risks that would block a production rollout."
    ),
    expected_output=(
        "A short review with up to three findings and a clear go / no-go recommendation."
    ),
    agent=reviewer,
)

crew = Crew(
    agents=[planner, executor, reviewer],
    tasks=[planning_task, execution_task, review_task],
    process=Process.sequential,
    verbose=True,
)


if __name__ == "__main__":
    result = crew.kickoff()
    print(result)
