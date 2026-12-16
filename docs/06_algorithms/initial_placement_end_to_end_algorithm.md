# Initial Placement End-to-End Algorithm (Phase 5.6)

1. **DAG & Workflow Construction:** Ingest `ApplicationDAGSpec`, validate acyclicity, extract workflows $W$ and chains $C_w$, and aggregate shared-microservice rates $\lambda_i(t)$.
2. **State & Forecast:** Read immutable `InfrastructureState`, normalize telemetry, and obtain `NetworkForecast` (with conservative fallback if `stale_l=1`).
3. **Candidate Generation:** Selected scheduler (`MAPPO`, `Centralized PPO`, `B1`–`B5`, or `OR-Tools`) proposes `CandidatePlacement` using `ActionMask`.
4. **Global Validation & Bounded Repair:** Validate Priority 1 & 2 constraints; if infeasible, invoke CP-SAT bounded repair ($\tau_{\text{repair}}$) and revalidate.
5. **SLO Admission & Commit:** If feasible, prepare transaction, reserve CPU/memory/bandwidth, commit placement, and start `SimPy` execution; otherwise `ADMISSION_REJECTED` (preserving running state).
