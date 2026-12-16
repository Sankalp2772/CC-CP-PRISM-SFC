# Migration-Aware Feasibility Validation (Phase 5.5)

**Assumption:** Stateless-migratable pods (`ASM-01`).

- **Initial Placement vs. Dynamic Rescheduling:** Initial placement has $x^{\text{prev}} = \emptyset$ (no migration overhead); dynamic rescheduling compares $x'(t)$ against $x^{\text{prev}}$.
- **Make-Before-Break Headroom:** For every migrating pod ($m_i=1$, $u \to v$), target node $v$ must satisfy $A_v^{\text{cpu}} \ge d_i^{\text{cpu}}, A_v^{\text{mem}} \ge d_i^{\text{mem}}$ *before* source pod $u$ is terminated, and link $P(u,v)$ must satisfy $B_l^{\text{used}} + b_i^{\text{mig}} \le \tilde{B}_l^{\text{avail}}$.
- **Hysteresis & Safety:** Migration is approved only if net chain latency gain exceeds $\sum_i c_i^{\text{mig}} m_i + \Delta_{\text{hyst}}$ (or hard/SLO failure requires it). A failed repair **never** overwrites $x^{\text{prev}}$.
