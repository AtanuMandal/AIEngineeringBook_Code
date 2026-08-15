"""
Chapter 9 — Multi-Agent Systems

CrewAI example: specialized agents working in a sequential pipeline.

Each role contributes a different perspective to the same enterprise delivery
problem: design, security review, scalability advice, and rollout planning.
"""

import os

from crewai import Agent, Crew, LLM, Process, Task


llm = LLM(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))
topic = "Build and deploy a secure AI-powered document processing pipeline for an enterprise"

tech_lead = Agent(
    role="TechLead",
    goal="Design the end-to-end solution architecture and delivery approach.",
    backstory="You lead enterprise AI platform delivery and prefer practical, implementation-ready designs.",
    llm=llm,
    verbose=True,
)

security_reviewer = Agent(
    role="SecurityReviewer",
    goal="Identify security, privacy, and governance weaknesses.",
    backstory="You review AI systems through a zero-trust and compliance-first lens.",
    llm=llm,
    verbose=True,
)

architect_advisor = Agent(
    role="ArchitectAdvisor",
    goal="Advise on scale, resilience, and long-term maintainability.",
    backstory="You optimize systems for enterprise growth and operational sustainability.",
    llm=llm,
    verbose=True,
)

project_manager = Agent(
    role="ProjectManager",
    goal="Turn the design into a staged rollout plan with milestones and owners.",
    backstory="You coordinate cross-functional delivery and reduce execution risk through clear sequencing.",
    llm=llm,
    verbose=True,
)

design_task = Task(
    description=f"Design the technical approach for: {topic}",
    expected_output="A system design covering ingestion, processing, storage, security, and operations.",
    agent=tech_lead,
)

security_task = Task(
    description="Review the design for security and compliance risks, then recommend concrete fixes.",
    expected_output="A prioritized security review with mitigations.",
    agent=security_reviewer,
)

scalability_task = Task(
    description="Advise on scalability, resiliency, and platform evolution based on the reviewed design.",
    expected_output="Architectural advice focused on scale and maintainability.",
    agent=architect_advisor,
)

rollout_task = Task(
    description="Create a rollout plan with phases, stakeholders, and risk controls.",
    expected_output="A phased rollout plan for enterprise delivery.",
    agent=project_manager,
)

crew = Crew(
    agents=[tech_lead, security_reviewer, architect_advisor, project_manager],
    tasks=[design_task, security_task, scalability_task, rollout_task],
    process=Process.sequential,
    verbose=True,
)


if __name__ == "__main__":
    print(crew.kickoff())

