# Infeasible Scenario Handling (Phase 3.6)

**Phase:** Phase 3.6 — Feasibility Enforcement  
**Principle:** The scheduler must **never** silently violate hard constraints.

---

## 1. Safe Behavior Matrix

| Infeasible Scenario | Detection Point | Safe System Behavior | Existing Running Placement |
| :--- | :--- | :--- | :--- |
| **No node has sufficient CPU/memory** | Action masking / OR-Tools validation | Reject incoming admission ($y_w(t)=0$) with `INSUFFICIENT_NODE_RESOURCES`. | **Preserved** untouched. |
| **Insufficient network bandwidth** | Link capacity check ($B_l^{\text{used}} > \tilde{B}_l^{\text{avail}}$) | Attempt alternate feasible placement/repair; if none exists, reject with `INSUFFICIENT_BANDWIDTH`. | **Preserved** untouched. |
| **All candidate placements violate SLOs** | Pre-admission SLO check ($L_{C_w} > D_w^{\text{SLO}}$) | Reject admission with `SLO_INFEASIBLE` (never trade SLOs for acceptance ratio). | **Preserved** untouched. |
| **Worker node becomes unavailable ($a_n=0$)** | Node health / telemetry | Exclude node $n$; trigger emergency rescheduling of affected pods to eligible nodes; reject new arrivals if capacity exhausted. | **Migrated** only if feasible target exists. |
| **Network telemetry is stale** | `stale_l(t) == 1` (`ASM-03`) | Switch predictor to conservative fallback $(\tilde{d}_l, \tilde{B}_l^{\text{avail}}) = (d_l^{\text{fallback}}, B_l^{\text{fallback}})$ and suppress non-critical migrations. | **Preserved** unless hard failure. |
| **Migration temporarily exceeds capacity** | Migration feasibility check | Abort migration (`m_i(t) = 0`); retain current placement if valid, or reject new admission. | **Preserved** untouched. |
