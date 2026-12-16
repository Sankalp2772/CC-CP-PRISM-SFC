# Infeasible Placement Workflow (Phase 4.3)

**Invariant:** Never silently violate hard constraints; preserve existing running placements whenever safe.

| Infeasible Condition | Workflow Behavior |
| :--- | :--- |
| **No node can host microservice** | Action mask is empty $\rightarrow$ `ADMISSION_REJECTED` (`INSUFFICIENT_NODE_RESOURCES`); running state preserved. |
| **Shared-link bandwidth insufficient** | OR-Tools validation fails $\rightarrow$ bounded repair $\rightarrow$ if still infeasible, `ADMISSION_REJECTED` (`INSUFFICIENT_BANDWIDTH`). |
| **Complete-chain SLO cannot be satisfied** | SLO check fails $\rightarrow$ bounded repair $\rightarrow$ if still infeasible, `ADMISSION_REJECTED` (`SLO_INFEASIBLE`). |
| **OR-Tools repair times out** | Solver returns timeout $\rightarrow$ treat as unrepairable $\rightarrow$ `ADMISSION_REJECTED` (`REPAIR_TIMEOUT`). |
| **Telemetry is stale** | `stale_l=1` $\rightarrow$ use conservative fallback $(\tilde{d}_l, \tilde{B}_l^{\text{avail}})$ and suppress non-critical migrations. |
| **Forecasting unavailable** | Predictor fallback $\rightarrow$ use last-known-good/conservative link values (`fallback_used=true`). |
| **Node fails during scheduling** | `a_n=0` detected $\rightarrow$ abort commit, invalidate snapshot, re-run observation excluding failed node. |
| **Migration lacks temporary headroom** | Headroom check fails $\rightarrow$ abort migration (`m_i=0`), preserve existing placement. |
