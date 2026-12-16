# PRISM-SFC Phase 6.7 — Integrated Scheduling Architecture

**Status:** `PHASE 6.7 — APPROVED`

## 1. Central Orchestrator (`src/orchestration/orchestrator.py`)
`IntegratedOrchestrator` unifies:
- **Schedulers:** `B1`–`B5` heuristics, `MAPPO`, and `CentralizedPPO` through a single `initial_placement()` / `reschedule()` interface.
- **Global Feasibility Gate:** `validate_global_feasibility()` -> `bounded_repair_placement()` (OR-Tools CP-SAT) -> independent revalidation -> `TransactionalMigrationManager.execute_transaction()`.
- **Observability:** `OrchestrationEvent` and `MigrationRecord` (`src/orchestration/events.py`) capture request ID, trigger, scheduler, candidate/final placements, repair status/distance, latency, solver/gen times, and placement versions.

## 2. Concurrency & Stale-State Protection
- `threading.RLock()` serializes overlapping orchestration and migration transactions.
- Optimistic concurrency via `expected_version` (`PlacementVersion.version`) rejects stale-snapshot commits (`STALE_SNAPSHOT_REJECTED`).
