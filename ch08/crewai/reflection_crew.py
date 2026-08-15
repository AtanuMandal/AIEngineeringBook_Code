"""
Chapter 8 — Planning, Reasoning, and Reflection

CrewAI example: a sequential reflection pattern with Researcher, Writer, and
Critic roles. The first agent gathers structured material, the second converts
it into a concise technical writeup, and the third critiques the draft with
specific improvement notes.
"""

import os

from crewai import Agent, Crew, LLM, Process, Task


llm = LLM(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))
topic = "Best practices for managing AI agent failures in production enterprise systems"

researcher = Agent(
    role="Researcher",
    goal="Gather and structure key information on AI agent failure management.",
    backstory="You organize operational lessons into crisp, decision-ready notes for engineering leaders.",
    llm=llm,
    verbose=True,
)

writer = Agent(
    role="Writer",
    goal="Turn technical notes into a concise enterprise writeup.",
    backstory="You explain platform design trade-offs clearly for architecture review audiences.",
    llm=llm,
    verbose=True,
)

critic = Agent(
    role="Critic",
    goal="Critique the writeup and identify concrete improvements.",
    backstory="You are a tough reviewer who focuses on gaps, ambiguity, and weak operational guidance.",
    llm=llm,
    verbose=True,
)

research_task = Task(
    description=f"Research the topic '{topic}' and produce structured notes covering causes, detection, recovery, and governance.",
    expected_output="Bullet-point research notes with clear sections and enterprise emphasis.",
    agent=researcher,
)

writing_task = Task(
    description=(
        "Use the research notes to write a concise technical brief for enterprise AI platform teams. "
        "Keep it under 500 words and emphasize practical controls."
    ),
    expected_output="A concise technical writeup suitable for an internal architecture review.",
    agent=writer,
)

critique_task = Task(
    description=(
        "Review the writeup and provide specific improvement notes. "
        "Focus on missing safeguards, vague language, and weak production practices."
    ),
    expected_output="A critique with at least five actionable improvement notes.",
    agent=critic,
)

crew = Crew(
    agents=[researcher, writer, critic],
    tasks=[research_task, writing_task, critique_task],
    process=Process.sequential,
    verbose=True,
)


if __name__ == "__main__":
    print(crew.kickoff())

