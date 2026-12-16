"""OR-Tools CP-SAT solver wrapper with explicit 5-status handling."""

from __future__ import annotations

from typing import Dict, Tuple
from ortools.sat.python import cp_model

from src.feasibility.result_models import SolverStatusLiteral

_STATUS_MAP: Dict[int, SolverStatusLiteral] = {
    cp_model.OPTIMAL: "OPTIMAL",
    cp_model.FEASIBLE: "FEASIBLE",
    cp_model.INFEASIBLE: "INFEASIBLE",
    cp_model.UNKNOWN: "UNKNOWN",
    cp_model.MODEL_INVALID: "MODEL_INVALID",
}


def solve_cpsat_model(
    model: cp_model.CpModel,
    timeout_s: float = 2.0,
    num_workers: int = 1,
) -> Tuple[cp_model.CpSolver, SolverStatusLiteral]:
    """Solve a CP-SAT model deterministically with bounded timeout."""
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(timeout_s)
    solver.parameters.num_search_workers = int(num_workers)
    solver.parameters.random_seed = 42
    raw_status = solver.Solve(model)
    status = _STATUS_MAP.get(raw_status, "UNKNOWN")
    return solver, status
