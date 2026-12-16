# PRISM-SFC Phase 6.7 — Rescheduling and Transactional Migration

## 1. Rescheduling Controller (`src/orchestration/rescheduling.py`)
- Evaluates triggers (`WORKLOAD_INCREASE`, `FORECAST_DEGRADATION`, `NODE_FAILURE`, `LINK_FAILURE`, `PERIODIC_CHECK`).
- Enforces configurable cooldown (`rescheduling_cooldown_s = 10.0s`) and suppresses no-op rescheduling when the current placement remains feasible.

## 2. Transactional Migration Manager (`src/orchestration/migration_manager.py`)
- **Make-before-break:** Validates `validate_migration_feasibility()` (headroom, migration bandwidth, hysteresis) before committing. Hysteresis is bypassed when recovering from an infeasible state (e.g., `NODE_FAILURE`).
- **Atomic Commit & Rollback:** Commits via `ClusterManager.apply_placement()`; on health-check failure or commit error, rolls back cleanly and preserves the original placement and version.
- **Limitation:** Simulation-level make-before-break only; live Kubernetes pod migration is deferred to Phase 6.8.
