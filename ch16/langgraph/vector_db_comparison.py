"""
Chapter 16 — Enterprise Retrieval and Agent Orchestration

Practical comparison: vector data platform trade-offs for enterprise workloads.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VectorPlatform:
    name: str
    managed_ops: int
    hybrid_search: int
    governance: int
    ecosystem_fit: int
    notes: str


PLATFORMS = [
    VectorPlatform(
        name="Azure AI Search",
        managed_ops=5,
        hybrid_search=5,
        governance=5,
        ecosystem_fit=5,
        notes="Strong fit for Microsoft-centric enterprises with integrated RBAC and hybrid retrieval.",
    ),
    VectorPlatform(
        name="Pinecone",
        managed_ops=5,
        hybrid_search=4,
        governance=3,
        ecosystem_fit=3,
        notes="Excellent managed vector performance with straightforward developer ergonomics.",
    ),
    VectorPlatform(
        name="PostgreSQL + pgvector",
        managed_ops=3,
        hybrid_search=4,
        governance=4,
        ecosystem_fit=4,
        notes="Good option when teams already run PostgreSQL and want SQL-first operations.",
    ),
    VectorPlatform(
        name="Weaviate",
        managed_ops=3,
        hybrid_search=4,
        governance=3,
        ecosystem_fit=3,
        notes="Flexible open-source option with strong extensibility and custom deployment control.",
    ),
]


def weighted_score(platform: VectorPlatform, *, latency_priority: float, governance_priority: float) -> float:
    ops_weight = 0.25
    hybrid_weight = 0.35 + latency_priority
    governance_weight = 0.25 + governance_priority
    ecosystem_weight = 0.15
    total_weight = ops_weight + hybrid_weight + governance_weight + ecosystem_weight

    score = (
        platform.managed_ops * ops_weight
        + platform.hybrid_search * hybrid_weight
        + platform.governance * governance_weight
        + platform.ecosystem_fit * ecosystem_weight
    )
    return round(score / total_weight, 3)


if __name__ == "__main__":
    workload_profiles = {
        "regulated-support": {"latency_priority": 0.05, "governance_priority": 0.25},
        "high-throughput-search": {"latency_priority": 0.30, "governance_priority": 0.05},
    }

    for profile, weights in workload_profiles.items():
        print(f"\n=== Workload: {profile} ===")
        ranked = sorted(
            (
                (weighted_score(p, **weights), p)
                for p in PLATFORMS
            ),
            key=lambda item: item[0],
            reverse=True,
        )

        for score, platform in ranked:
            print(f"- {platform.name:22} score={score:.3f} | {platform.notes}")
