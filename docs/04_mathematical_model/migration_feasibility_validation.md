# Migration Feasibility and Stability Validation (Part E)

**Phase:** Phase 3.6–3.7 — Migration Validation  
**Assumption:** Stateless-migratable pods (`ASM-01`); stateful live migration is not claimed.

---

## 1. Migration Feasibility Checks

When $m_i(t) = 1$ (pod $i$ moves from $u$ to $v \neq u$):
1. **Temporary Resource Headroom:** Target node $v$ must have sufficient available CPU/memory ($A_v^{\text{cpu}}(t) \ge d_i^{\text{cpu}}, A_v^{\text{mem}}(t) \ge d_i^{\text{mem}}$) *before* source pod teardown (make-before-break) so migration never causes temporary capacity overflow.
2. **Migration Bandwidth & Duration:** Image/container startup and control-plane transfer consume temporary bandwidth $b_i^{\text{mig}}$ over $P(u, v)$ for duration $\tau_i^{\text{mig}}$; if $B_l^{\text{used}} + b_i^{\text{mig}} > \tilde{B}_l^{\text{avail}}$, migration is deferred or aborted.
3. **Anti-Thrashing & Hysteresis:** Migration is triggered only on hard/SLO violation risk or when expected chain latency improvement exceeds $\sum_i c_i^{\text{mig}} m_i(t) + \Delta_{\text{hyst}}$ (numerical $\Delta_{\text{hyst}}$ deferred to Phase 4).
4. **Safe Fallback:** If migration would temporarily worsen SLOs or exceed capacity, $m_i(t) = 0$ and the current placement is preserved.
