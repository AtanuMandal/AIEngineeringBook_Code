"""
Chapter 4 — Prompt Engineering Fundamentals

CrewAI example: chain-of-thought reasoning through agent role decomposition.

The Analyst agent is instructed to reason step-by-step before drawing
conclusions. The Advisor agent converts that detailed reasoning into a single
actionable recommendation — mirroring the CoT pattern at the workflow level.
"""

import os

from crewai import Agent, Crew, LLM, Process, Task


llm = LLM(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))

analyst = Agent(
    role="Systems Analyst",
    goal="Reason through engineering trade-offs step by step before drawing any conclusion.",
    backstory=(
        "You think out loud, laying out evidence for every trade-off before committing "
        "to a position. You never skip steps or jump to conclusions."
    ),
    llm=llm,
    verbose=True,
)

advisor = Agent(
    role="Engineering Advisor",
    goal="Distil detailed analysis into the single most important recommendation.",
    backstory=(
        "You receive thorough reasoning from analysts and translate it into the one "
        "thing an engineering team needs to act on right now."
    ),
    llm=llm,
    verbose=True,
)

analysis_task = Task(
    description=(
        "Reason step by step through this question:\n\n"
        "Should an enterprise team build a single general-purpose LLM agent "
        "or multiple specialised agents for a customer support platform? "
        "Walk through latency, cost, reliability, and long-term maintainability "
        "before reaching a conclusion."
    ),
    expected_output=(
        "A step-by-step chain of reasoning that examines each dimension "
        "and ends with a balanced conclusion."
    ),
    agent=analyst,
)

recommendation_task = Task(
    description=(
        "Based on the analysis above, give one clear architectural recommendation "
        "in two sentences: the recommendation itself and the single strongest reason for it."
    ),
    expected_output=(
        "One recommendation sentence followed by one rationale sentence."
    ),
    agent=advisor,
)

crew = Crew(
    agents=[analyst, advisor],
    tasks=[analysis_task, recommendation_task],
    process=Process.sequential,
    verbose=True,
)


if __name__ == "__main__":
    result = crew.kickoff()
    print(result)
