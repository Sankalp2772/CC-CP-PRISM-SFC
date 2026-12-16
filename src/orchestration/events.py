"""Structured observability event and migration records for PRISM-SFC."""

from __future__ import annotations

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class MigrationRecord(BaseModel):
    """Structured record of a transactional migration."""

    success: bool
    rolled_back: bool = False
    moved_microservices: List[str] = Field(default_factory=list)
    migration_count: int = 0
    migration_duration_ms: float = 0.0
    migration_overhead_mbps: float = 0.0
    outcome: str = ""
    reason: str = ""


class OrchestrationEvent(BaseModel):
    """Unified observability record for initial placement and rescheduling."""

    request_id: str
    trigger: str
    trigger_reason: str
    scheduler_used: str
    forecast_model_selected: str = "none"
    current_assignments: Dict[str, str] = Field(default_factory=dict)
    proposed_assignments: Dict[str, str] = Field(default_factory=dict)
    final_assignments: Optional[Dict[str, str]] = None
    pre_repair_feasible: bool = False
    repair_status: str = "NOT_NEEDED"
    repair_distance: int = 0
    rejection_or_fallback_reason: str = ""
    final_feasible: bool = False
    predicted_latency_ms: float = 0.0
    mean_cpu_utilization: float = 0.0
    mean_mem_utilization: float = 0.0
    mean_link_utilization: float = 0.0
    candidate_gen_time_ms: float = 0.0
    solver_time_ms: float = 0.0
    migration: Optional[MigrationRecord] = None
    version_before: int = 0
    version_after: int = 0
