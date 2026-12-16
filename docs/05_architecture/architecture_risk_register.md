# Architecture Risk Register (Phase 4.5)

| Risk | Cause | Impact | Detection | Mitigation | Remaining Limitation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Forecast Staleness** | Delayed telemetry | Suboptimal placement | `stale_l == 1` | Conservative fallback + suppress non-critical migrations | Reduced proactivity |
| **Prediction Errors** | Abrupt burst / drift | Misrouted pods | `Prediction MAE/RMSE` | Safety margin $\delta_w$ + `OR-Tools` gate | Cannot eliminate tail errors |
| **Scheduler Latency** | Large neural forward pass | Delayed decisions | `Scheduling Decision Time` | Lightweight policy + `TBD` latency budget | Hardware-dependent |
| **OR-Tools Timeout** | Complex repair instance | Blocked admission | Solver timeout | Bounded repair timeout $\rightarrow$ safe rejection | May reject rare feasible plans |
| **State Inconsistency** | Concurrent updates | Double-allocation | `state_version` mismatch | Immutable snapshots + single-writer commit | — |
| **Migration Failure** | Target overload / timeout | Disruption | Readiness probe | Make-before-break + automatic rollback | Transient overhead |
| **Sim-to-Real Gap** | Idealized `SimPy` | Real K8s divergence | Phase 7 comparison | Clean adapter separation + honest reporting | Simulation-first scope |
| **K8s Observability** | Scrape/sampling lag | Delayed SLO alerts | Missing spans | Window aggregation + fallback | Control-plane lag |
| **Resource Contention** | Concurrent bursts | Queueing spikes | `CPU/Mem Utilization` | Load-proportional CPU model + SLO gate | Single-pod-per-ms assumption |
| **Scheduling Oscillation** | Noisy forecasts | Thrashing | `Unnecessary Rescheduling Rate` | Hysteresis $\Delta_{\text{hyst}}$ + migration penalty | Requires Phase 5/6 tuning |
