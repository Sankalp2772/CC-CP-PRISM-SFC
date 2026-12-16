# Migration Manager Component Design (Phase 4.2)

**Assumption:** Stateless-migratable pods (`ASM-01`); stateful live migration is not claimed.

## 1. Internal Modules
- **Placement Comparator:** Retrieves previous placement $x^{\text{prev}}$ and compares with candidate $x(t)$ to compute $m_i(t) \in \{0,1\}$.
- **Migration Eligibility & Headroom Checker:** Verifies target node $v$ has temporary make-before-break CPU/memory headroom ($A_v^{\text{cpu}} \ge d_i^{\text{cpu}}, A_v^{\text{mem}} \ge d_i^{\text{mem}}$) and link $P(u,v)$ has temporary migration bandwidth $b_i^{\text{mig}}$.
- **Overhead & Hysteresis Evaluator:** Estimates stateless migration overhead $c_i^{\text{mig}}$ and verifies net chain latency improvement exceeds $\sum_i c_i^{\text{mig}} m_i(t) + \Delta_{\text{hyst}}$ (numerical $\Delta_{\text{hyst}}$ deferred).
- **Migration Plan Generator & Rollback Handler:** Emits `MigrationPlan`; if execution fails or violates headroom, aborts ($m_i(t)=0$) and rolls back to $x^{\text{prev}}$.
