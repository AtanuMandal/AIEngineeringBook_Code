from __future__ import annotations

from dataclasses import dataclass, field

from schemas.research_request import ResearchRequest


@dataclass(frozen=True)
class PlanStep:
    name: str
    intent: str


@dataclass(frozen=True)
class ResearchPlan:
    objective: str
    steps: list[PlanStep] = field(default_factory=list)


def build_plan(request: ResearchRequest) -> ResearchPlan:
    return ResearchPlan(
        objective=request.objective,
        steps=[
            PlanStep("scope", "Clarify tenant and policy boundaries."),
            PlanStep("discover", "Gather evidence across configured providers."),
            PlanStep("synthesize", "Produce findings with citations and open gaps."),
        ],
    )
