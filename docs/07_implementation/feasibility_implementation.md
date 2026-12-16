# PRISM-SFC Phase 6.4 — Global Feasibility Validation Implementation

**Status:** `PHASE 6.4–6.5 — GLOBAL FEASIBILITY, BOUNDED REPAIR AND MAPPO IMPLEMENTED AND VALIDATED, AWAITING HUMAN REVIEW`

## 1. Modules (`src/feasibility/`)
- `result_models.py`: `ConstraintViolation`, `FeasibilityResult`, `RepairResult`, `SolverStatusLiteral`.
- `validator.py`: `validate_global_feasibility()` — deterministic global validation of:
  1. Assignment completeness and node availability/eligibility.
  2. Aggregate CPU and memory capacity (shared microservices counted once).
  3. Shared-link bandwidth using `B_existing_l + B_candidate_l <= B_capacity_l`.
  4. Complete-chain SLOs with parallel branch synchronization (`max`), conditional paths, detached asynchronous `notification`, and conservative safety margin `delta_w`.
- `migration_validator.py`: `validate_migration_feasibility()` — make-before-break resource headroom, migration bandwidth, and hysteresis.
- `safe_fallback.py`: `preserve_existing_or_reject()` — preserves existing valid placements on failed repair.
