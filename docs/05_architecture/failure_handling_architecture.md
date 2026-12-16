# Failure Handling and Safety Architecture (Phase 4.1)

**Phase:** Phase 4.1 — Failure Handling & Safety

---

| Failure Scenario | Detection | Safe System Response |
| :--- | :--- | :--- |
| **XGBoost prediction unavailable** | Predictor exception / null output | Fall back to last-known-good or conservative baseline link estimates; log `fallback_used=true`. |
| **Telemetry is stale** | `stale_l(t) == 1` | Use conservative fallback $(\tilde{d}_l, \tilde{B}_l^{\text{avail}})$ and suppress non-critical migrations. |
| **MAPPO produces invalid candidate** | Action mask / schema / OR-Tools check | Trigger OR-Tools bounded repair; if repair fails, fall back to heuristic baseline or safe rejection. |
| **OR-Tools cannot find feasible repair** | Solver `INFEASIBLE` / timeout | Emit `REJECTED` (`NO_FEASIBLE_PLACEMENT`); **preserve existing running placements**. |
| **Worker node becomes unavailable** | `a_n(t) == 0` | Exclude node $n$; trigger emergency rescheduling of affected pods; reject new arrivals if capacity exhausted. |
| **Network bandwidth insufficient** | $B_l^{\text{used}} > \tilde{B}_l^{\text{avail}}$ | Attempt alternate placement; if none feasible, reject admission safely. |
| **Migration fails** | Headroom check / execution error | Abort migration ($m_i(t)=0$), roll back to previous placement $x^{\text{prev}}$. |
| **No placement satisfies SLO** | $L_{C_w} + \delta_w > D_w^{\text{SLO}}$ | Reject request (`SLO_INFEASIBLE`); never trade SLOs for acceptance ratio. |
| **Simulation & monitoring disagree** | Cross-check assertion / reconciliation | Halt/flag discrepancy in run metadata; treat `SimPy` ground-truth state as authoritative for hard constraints. |
