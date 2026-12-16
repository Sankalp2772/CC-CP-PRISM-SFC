"""Bounded OR-Tools CP-SAT repair minimizing Hamming distance from candidate placement."""

from __future__ import annotations

import time
from typing import Dict, List, Optional

from src.application_model.models import ApplicationDAG
from src.feasibility.constraint_model import build_cpsat_model
from src.feasibility.ortools_solver import solve_cpsat_model
from src.feasibility.result_models import RepairResult
from src.feasibility.safe_fallback import preserve_existing_or_reject
from src.feasibility.validator import validate_global_feasibility
from src.infrastructure.models import InfrastructureSnapshot, NetworkTelemetry


def bounded_repair_placement(
    candidate_assignments: Dict[str, str],
    dag: ApplicationDAG,
    snapshot: InfrastructureSnapshot,
    telemetry: Dict[str, NetworkTelemetry] | None = None,
    arrival_rate_rps: float = 25.0,
    slo_safety_margin_ms: float = 5.0,
    timeout_s: float = 2.0,
    existing_assignments: Optional[Dict[str, str]] = None,
) -> RepairResult:
    """Repair an infeasible candidate placement by minimizing Hamming distance with deterministic tie-breaking."""
    t0 = time.perf_counter()
    model, x, ms_ids, node_ids = build_cpsat_model(
        dag=dag,
        snapshot=snapshot,
        telemetry=telemetry,
        arrival_rate_rps=arrival_rate_rps,
        slo_safety_margin_ms=slo_safety_margin_ms,
    )

    # Objective: minimize 0.5 * sum(|x_new[i,n] - x_cand[i,n]|)
    # Since sum_n x_new[i,n] = 1, |x_new - x_cand| = (1 - x_new[i, c_i]) + sum_{n != c_i} x_new[i, n] = 2 * (1 - x_new[i, c_i]).
    # Scaled by 1000 plus tiny lexicographic tie-breaking weight (i_idx * len(node_ids) + n_idx)
    obj_terms = []
    for i_idx, i in enumerate(ms_ids):
        cand_n = candidate_assignments.get(i)
        for n_idx, n in enumerate(node_ids):
            tie_weight = i_idx * len(node_ids) + n_idx
            if n == cand_n:
                obj_terms.append(1000 * (1 - x[(i, n)]) + tie_weight * x[(i, n)])
            else:
                obj_terms.append(tie_weight * x[(i, n)])
    model.Minimize(sum(obj_terms))

    solver, status = solve_cpsat_model(model, timeout_s=timeout_s)

    if status not in ("OPTIMAL", "FEASIBLE"):
        preserved, fallback_assign, reason = preserve_existing_or_reject(existing_assignments)
        if status == "UNKNOWN":
            reason = f"Solver timed out (UNKNOWN); not proof of infeasibility. {reason}"
        return RepairResult(
            repaired=False,
            solver_status=status,
            repaired_assignments=fallback_assign if preserved else None,
            revalidation=None,
            repair_duration_ms=(time.perf_counter() - t0) * 1000.0,
            fallback_used=preserved,
            reason=reason,
        )

    repaired_assign: Dict[str, str] = {}
    for i in ms_ids:
        for n in node_ids:
            if solver.Value(x[(i, n)]) == 1:
                repaired_assign[i] = n
                break

    changed = [i for i in ms_ids if repaired_assign.get(i) != candidate_assignments.get(i)]
    reval = validate_global_feasibility(
        assignments=repaired_assign,
        dag=dag,
        snapshot=snapshot,
        telemetry=telemetry,
        arrival_rate_rps=arrival_rate_rps,
        slo_safety_margin_ms=slo_safety_margin_ms,
    )

    if not reval.feasible:
        preserved, fallback_assign, reason = preserve_existing_or_reject(existing_assignments)
        return RepairResult(
            repaired=False,
            solver_status=status,
            repaired_assignments=fallback_assign if preserved else None,
            changed_microservices=changed,
            hamming_distance=len(changed),
            revalidation=reval,
            repair_duration_ms=(time.perf_counter() - t0) * 1000.0,
            fallback_used=preserved,
            reason=f"Independent revalidation failed after repair. {reason}",
        )

    return RepairResult(
        repaired=True,
        solver_status=status,
        repaired_assignments=repaired_assign,
        changed_microservices=changed,
        hamming_distance=len(changed),
        revalidation=reval,
        repair_duration_ms=(time.perf_counter() - t0) * 1000.0,
        fallback_used=False,
        reason="Repaired and independently revalidated.",
    )
