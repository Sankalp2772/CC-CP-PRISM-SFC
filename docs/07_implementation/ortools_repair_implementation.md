# PRISM-SFC Phase 6.4 — OR-Tools CP-SAT Bounded Repair Implementation

## 1. CP-SAT Formulation (`src/feasibility/constraint_model.py`)
- Scaled integer representation (`scale_factor = 1000`).
- Binary assignment variables `x[i, n]` with availability/eligibility pre-filtering.
- Linearized edge placement indicators `y[e, n1, n2] = x[src, n1] * x[dst, n2]` for shared-link bandwidth aggregation and placement-dependent communication latency.
- Auxiliary stage-completion variables with `AddMaxEquality` for parallel branch synchronization.

## 2. Solver & Bounded Repair (`ortools_solver.py`, `bounded_repair.py`)
- Explicit 5-status mapping: `OPTIMAL`, `FEASIBLE`, `INFEASIBLE`, `UNKNOWN`, `MODEL_INVALID`.
- `UNKNOWN` (timeout) is never interpreted as proof of infeasibility.
- Minimizes Hamming distance `0.5 * sum(|x_new - x_cand|)` with deterministic lexicographic tie-breaking.
- Every repaired placement is independently revalidated via `validate_global_feasibility()` before admission.
- Integrated with `B1`–`B5` via `src/schedulers/pipeline.py` (`execute_with_feasibility_gate`).
