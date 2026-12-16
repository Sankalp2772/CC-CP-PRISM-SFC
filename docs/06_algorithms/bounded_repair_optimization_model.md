# Bounded Repair Optimization Model (Phase 5.5)

Given an infeasible candidate $x^{\text{cand}}_{i,n}(t)$, OR-Tools CP-SAT solves:

$$\min_{x', z'} \frac{1}{2} \sum_{i \in V} \sum_{n \in N_i} \left| x'_{i,n} - x^{\text{cand}}_{i,n}(t) \right|$$

subject to all Priority 1 & Priority 2 hard constraints (assignment, node availability, CPU/memory, link availability/residual bandwidth $B_l^{\text{cand}} \le \tilde{B}_l^{\text{avail}}$, and complete-chain SLOs $L_{C_w} + \delta_w \le D_w^{\text{SLO}}$), within configurable solver timeout $\tau_{\text{repair}}$ and search budget. Equally good repairs are broken deterministically by lexicographic `(ms_id, node_id)` order without inventing objective weights.
