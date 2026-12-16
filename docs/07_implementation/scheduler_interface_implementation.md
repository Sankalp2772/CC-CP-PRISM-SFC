# PRISM-SFC Phase 6.3 — Scheduler Interface Implementation

## 1. Contracts (`src/schedulers/interface.py`)
- **`SchedulerContext`** (frozen dataclass): Provides `dag: ApplicationDAG`, `snapshot: InfrastructureSnapshot`, `telemetry: Dict[str, NetworkTelemetry]`, `forecasts: Dict[str, NetworkForecastResult]`, `arrival_rate_rps: float`, and `current_time_s: float`. No scheduler can mutate the infrastructure snapshot.
- **`CandidatePlacement`**: Returns `scheduler_id`, `assignments: Dict[str, str]`, `decision_time_ms: float`, `complete: bool`, and `diagnostics: Dict[str, Any]`.
- **`BaseScheduler`**: Abstract base class defining `schedule(self, context: SchedulerContext) -> CandidatePlacement`.

## 2. Registry & Preliminary Local Precheck
- **`src/schedulers/registry.py`**: `SCHEDULER_REGISTRY` maps `"B1"`..`"B5"` to their respective classes via `create_scheduler(name)`.
- **`src/schedulers/precheck.py`**: `local_node_precheck(candidate, dag, snapshot)` performs preliminary node-level eligibility and CPU/memory capacity checks only. Global shared-link bandwidth and complete-chain SLO validation via OR-Tools CP-SAT is deferred to Phase 6.4.
