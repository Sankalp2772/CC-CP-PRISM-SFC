"""Unified scheduling + global feasibility + bounded repair pipeline for B1-B5 and MAPPO."""

from __future__ import annotations

from typing import Dict, Optional
from pydantic import BaseModel

from src.feasibility.bounded_repair import bounded_repair_placement
from src.feasibility.result_models import FeasibilityResult, RepairResult
from src.feasibility.validator import validate_global_feasibility
from src.schedulers.interface import BaseScheduler, CandidatePlacement, SchedulerContext
from src.schedulers.precheck import LocalPrecheckResult, local_node_precheck


class AdmissionResult(BaseModel):
    """Unified admission outcome after local precheck, global validation, and optional repair."""

    admitted: bool
    scheduler_id: str
    final_assignments: Optional[Dict[str, str]] = None
    candidate: Dict
    local_precheck: Dict
    global_validation: FeasibilityResult
    repair_result: Optional[RepairResult] = None
    was_repaired: bool = False
    reason: str = ""


def execute_with_feasibility_gate(
    scheduler: BaseScheduler,
    context: SchedulerContext,
    allow_repair: bool = True,
    slo_safety_margin_ms: float = 5.0,
    repair_timeout_s: float = 2.0,
    existing_assignments: Optional[Dict[str, str]] = None,
) -> AdmissionResult:
    """Run candidate -> local precheck -> global validation -> bounded repair -> revalidation -> admission."""
    cand: CandidatePlacement = scheduler.schedule(context)
    pre: LocalPrecheckResult = local_node_precheck(cand, context.dag, context.snapshot)
    val: FeasibilityResult = validate_global_feasibility(
        assignments=cand.assignments,
        dag=context.dag,
        snapshot=context.snapshot,
        telemetry=context.telemetry,
        arrival_rate_rps=context.arrival_rate_rps,
        slo_safety_margin_ms=slo_safety_margin_ms,
    )

    if val.feasible:
        return AdmissionResult(
            admitted=True,
            scheduler_id=cand.scheduler_id,
            final_assignments=dict(cand.assignments),
            candidate=cand.__dict__,
            local_precheck=pre.__dict__,
            global_validation=val,
            was_repaired=False,
            reason="Candidate passed global feasibility validation.",
        )

    if not allow_repair:
        return AdmissionResult(
            admitted=False,
            scheduler_id=cand.scheduler_id,
            final_assignments=dict(existing_assignments) if existing_assignments else None,
            candidate=cand.__dict__,
            local_precheck=pre.__dict__,
            global_validation=val,
            was_repaired=False,
            reason="Candidate failed global validation and repair is disabled.",
        )

    rep: RepairResult = bounded_repair_placement(
        candidate_assignments=cand.assignments,
        dag=context.dag,
        snapshot=context.snapshot,
        telemetry=context.telemetry,
        arrival_rate_rps=context.arrival_rate_rps,
        slo_safety_margin_ms=slo_safety_margin_ms,
        timeout_s=repair_timeout_s,
        existing_assignments=existing_assignments,
    )

    if rep.repaired and rep.repaired_assignments is not None:
        return AdmissionResult(
            admitted=True,
            scheduler_id=cand.scheduler_id,
            final_assignments=rep.repaired_assignments,
            candidate=cand.__dict__,
            local_precheck=pre.__dict__,
            global_validation=val,
            repair_result=rep,
            was_repaired=True,
            reason="Candidate repaired via OR-Tools CP-SAT and independently revalidated.",
        )

    return AdmissionResult(
        admitted=False,
        scheduler_id=cand.scheduler_id,
        final_assignments=rep.repaired_assignments,  # preserved existing if any, else None
        candidate=cand.__dict__,
        local_precheck=pre.__dict__,
        global_validation=val,
        repair_result=rep,
        was_repaired=False,
        reason=rep.reason,
    )
