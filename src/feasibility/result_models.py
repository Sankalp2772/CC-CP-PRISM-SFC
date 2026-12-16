"""Structured result models for global feasibility validation and bounded repair."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field

SolverStatusLiteral = Literal["OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN", "MODEL_INVALID"]


class ConstraintViolation(BaseModel):
    """Structured description of a single violated hard constraint."""

    category: Literal[
        "COMPLETENESS",
        "NODE_AVAILABILITY",
        "NODE_ELIGIBILITY",
        "NODE_CPU",
        "NODE_MEMORY",
        "LINK_AVAILABILITY",
        "LINK_BANDWIDTH",
        "WORKFLOW_SLO",
        "MIGRATION_HEADROOM",
        "MIGRATION_BANDWIDTH",
    ]
    entity_id: str
    message: str
    observed_value: float = 0.0
    limit_value: float = 0.0


class FeasibilityResult(BaseModel):
    """Result of deterministic global validation."""

    feasible: bool
    violations: List[ConstraintViolation] = Field(default_factory=list)
    workflow_latencies_ms: Dict[str, float] = Field(default_factory=dict)
    link_candidate_traffic_mbps: Dict[str, float] = Field(default_factory=dict)
    validation_duration_ms: float = 0.0


class RepairResult(BaseModel):
    """Result of bounded OR-Tools CP-SAT repair."""

    repaired: bool
    solver_status: SolverStatusLiteral
    repaired_assignments: Optional[Dict[str, str]] = None
    changed_microservices: List[str] = Field(default_factory=list)
    hamming_distance: int = 0
    revalidation: Optional[FeasibilityResult] = None
    repair_duration_ms: float = 0.0
    fallback_used: bool = False
    reason: str = ""
