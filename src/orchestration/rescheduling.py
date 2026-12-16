"""Rescheduling trigger evaluation, cooldown enforcement, and oscillation prevention."""

from __future__ import annotations

from typing import Dict, Tuple

from src.application_model.models import ApplicationDAG
from src.feasibility.validator import validate_global_feasibility
from src.infrastructure.models import InfrastructureSnapshot, NetworkTelemetry


class ReschedulingController:
    """Evaluates rescheduling triggers with cooldown and no-op suppression."""

    def __init__(
        self,
        cooldown_s: float = 10.0,
        hysteresis_min_improvement_ms: float = 5.0,
    ) -> None:
        self.cooldown_s = cooldown_s
        self.hysteresis_min_improvement_ms = hysteresis_min_improvement_ms
        self.last_reschedule_time_s: float = -1e9

    def should_reschedule(
        self,
        trigger: str,
        current_time_s: float,
        dag: ApplicationDAG,
        snapshot: InfrastructureSnapshot,
        telemetry: Dict[str, NetworkTelemetry],
        arrival_rate_rps: float,
        slo_safety_margin_ms: float = 5.0,
        force: bool = False,
    ) -> Tuple[bool, str]:
        """Decide whether rescheduling is warranted based on feasibility, trigger, and cooldown."""
        if not force and (current_time_s - self.last_reschedule_time_s) < self.cooldown_s:
            return False, f"Cooldown active ({current_time_s - self.last_reschedule_time_s:.2f}s < {self.cooldown_s:.2f}s)."

        current_assign = snapshot.placement.assignments
        if not current_assign:
            return True, f"No active placement; trigger={trigger}."

        val = validate_global_feasibility(
            assignments=current_assign,
            dag=dag,
            snapshot=snapshot,
            telemetry=telemetry,
            arrival_rate_rps=arrival_rate_rps,
            slo_safety_margin_ms=slo_safety_margin_ms,
        )
        if not val.feasible:
            return True, f"Current placement infeasible under {trigger}: {val.violations[0].message}"

        if trigger in ("WORKLOAD_INCREASE", "FORECAST_DEGRADATION", "NODE_FAILURE", "LINK_FAILURE"):
            return True, f"Event trigger {trigger} requires candidate evaluation."

        return False, "Current placement remains feasible; no-op rescheduling suppressed."

    def record_reschedule(self, current_time_s: float) -> None:
        self.last_reschedule_time_s = current_time_s
