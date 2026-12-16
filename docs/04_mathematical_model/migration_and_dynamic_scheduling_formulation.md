# Migration and Dynamic Scheduling Formulation (Part F)

**Phase:** Phase 3.5 — Dynamic Scheduling & Migration  
**Note:** Final hysteresis thresholds and prediction horizons are deferred to Phase 4/experimental design.

---

## 1. Dynamic Rescheduling Condition

At orchestration step $t$, let $x^{\text{prev}}$ be the current placement and $x(t)$ be a candidate new placement evaluated under forecasted network conditions $(\tilde{d}_l(t), \tilde{B}_l^{\text{avail}}(t))$ and current node availability.

Migration is worthwhile only when **either**:
1. **Hard Constraint / SLO Violation Risk:** $x^{\text{prev}}$ violates (or is predicted to violate) node/link capacity or workflow SLO $L_{C_w}(t) > D_w^{\text{SLO}}$, **or**
2. **Net-Beneficial Latency Improvement:** The predicted chain latency reduction exceeds the normalized migration overhead plus a configurable hysteresis margin $\Delta_{\text{hyst}}$:
   $$\sum_{w \in W} p_w(t) \left( L_{C_w}(x^{\text{prev}}, t) - L_{C_w}(x(t), t) \right) > \sum_{i \in V} c_i^{\text{mig}} \, m_i(t) + \Delta_{\text{hyst}}$$

This discourages repeated oscillatory migrations caused by transient network noise while preserving stateless-migratable adaptability.
