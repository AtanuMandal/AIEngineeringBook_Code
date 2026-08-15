import os

from crewai import Agent, Crew, LLM, Process, Task


llm = LLM(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))

researcher = Agent(
    role="AI Strategy Researcher",
    goal="Explain the practical benefits and risks of agentic systems in the enterprise.",
    backstory="You help engineering leaders evaluate new AI capabilities without hype.",
    llm=llm,
    verbose=True,
)

writer = Agent(
    role="Technical Writer",
    goal="Turn research notes into a concise briefing for engineering teams.",
    backstory="You write for senior developers and architects who want clarity.",
    llm=llm,
    verbose=True,
)

research_task = Task(
    description=(
        "Identify the three biggest differences between a simple LLM chatbot and an "
        "agentic enterprise system."
    ),
    expected_output="A bullet list with clear trade-offs.",
    agent=researcher,
)

briefing_task = Task(
    description=(
        "Convert the research into a short executive briefing for an engineering audience."
    ),
    expected_output="A crisp briefing with a short intro and three action-oriented bullets.",
    agent=writer,
)

crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, briefing_task],
    process=Process.sequential,
    verbose=True,
)


if __name__ == "__main__":
    result = crew.kickoff()
    print(result)
