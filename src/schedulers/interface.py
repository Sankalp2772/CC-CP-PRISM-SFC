"""Common scheduler interface, context, and candidate placement contracts."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List
from pydantic import BaseModel, ConfigDict, Field

from src.application_model.models import ApplicationDAG
from src.forecasting.inference import NetworkForecastResult
from src.infrastructure.models import InfrastructureSnapshot, NetworkTelemetry


class SchedulerContext(BaseModel):
    """Immutable scheduling input context shared identically across all schedulers."""

    model_config = ConfigDict(frozen=True)

    dag: ApplicationDAG
    snapshot: InfrastructureSnapshot
    telemetry: Dict[str, NetworkTelemetry] = Field(default_factory=dict)
    forecasts: Dict[str, NetworkForecastResult] = Field(default_factory=dict)
    arrival_rate_rps: float = Field(..., ge=0.0)
    current_time_s: float = Field(default=0.0, ge=0.0)


class CandidatePlacement(BaseModel):
    """Candidate placement output returned by any scheduler without mutating state."""

    scheduler_id: str
    assignments: Dict[str, str] = Field(default_factory=dict)
    decision_time_ms: float = Field(..., ge=0.0)
    complete: bool = Field(default=True)
    diagnostics: Dict[str, Any] = Field(default_factory=dict)


class LocalPrecheckResult(BaseModel):
    """Preliminary node-level eligibility and capacity check (NOT global feasibility)."""

    locally_feasible: bool
    violations: List[str] = Field(default_factory=list)
    note: str = Field(
        default="Preliminary node-level precheck only; global OR-Tools CP-SAT validation deferred to Phase 6.4."
    )


class BaseScheduler(ABC):
    """Common interface for B1-B5 heuristics, RL policies, and optimization baselines."""

    scheduler_id: str

    @abstractmethod
    def schedule(self, context: SchedulerContext) -> CandidatePlacement:
        """Generate a CandidatePlacement from an immutable SchedulerContext."""
