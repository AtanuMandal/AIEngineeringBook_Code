import os

from crewai import Agent, Crew, LLM, Process, Task


llm = LLM(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))

historian = Agent(
    role="AI Historian",
    goal="Explain how earlier AI eras shaped modern agent patterns.",
    backstory="You connect historical shifts in AI to current engineering practice.",
    llm=llm,
    verbose=True,
)

architect = Agent(
    role="Enterprise Architect",
    goal="Translate history into design lessons for modern AI platforms.",
    backstory="You turn technical history into architectural guidance.",
    llm=llm,
    verbose=True,
)

timeline_task = Task(
    description=(
        "Summarize the transition from expert systems to foundation models in five concise points."
    ),
    expected_output="A five-point timeline in plain language.",
    agent=historian,
)

lesson_task = Task(
    description=(
        "Extract three design lessons that an enterprise AI team should carry into agentic systems."
    ),
    expected_output="Three lessons with one sentence each on why they matter.",
    agent=architect,
)

crew = Crew(
    agents=[historian, architect],
    tasks=[timeline_task, lesson_task],
    process=Process.sequential,
    verbose=True,
)


if __name__ == "__main__":
    print(crew.kickoff())
