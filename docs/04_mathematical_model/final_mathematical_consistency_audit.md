# Final Mathematical Consistency Audit (Phase 3.7)

**Phase:** Phase 3.7 — Final Mathematical Model Validation

---

## 1. Equation & Domain Audit

1. **Binary Domains:** $x_{i,n}(t) \in \{0,1\}$, $z_{i,j,u,v}(t) \in \{0,1\}$, $m_i(t) \in \{0,1\}$, $y_w(t) \in \{0,1\}$ — all integer/binary domains verified.
2. **Migration Indicator:** $m_i(t) = \frac{1}{2}\sum_{n \in N_i} |x_{i,n}(t) - x_{i,n}^{\text{prev}}|$ equals $0$ if unmoved and $1$ if moved between two valid single-node assignments ($\sum_n x_{i,n} = 1$).
3. **Edge-Pair Linearization:** $z_{i,j,u,v} \le x_{i,u}$, $z_{i,j,u,v} \le x_{j,v}$, $z_{i,j,u,v} \ge x_{i,u} + x_{j,v} - 1$ is exact for binary $x$.
4. **Summation Ranges & Units:**
   - Node CPU/Mem: $\sum_{i \in V} d_i^{\text{cpu}} x_{i,n}(t) \le C_n^{\text{cpu}}$ (`vCPU` $\le$ `vCPU`).
   - Link Bandwidth: $\sum_{(i,j)\in E} \sum_{u \neq v, l \in P(u,v)} b_{i,j}(t) z_{i,j,u,v}(t) \le \tilde{B}_l^{\text{avail}}(t)$ (`Mbps` $\le$ `Mbps`).
   - Chain Latency: $L_{C_w}(t)$ sums `ms` + `ms` (`ms` $\le$ `ms`).
5. **Parallel & Async Handling:** Parallel branches use $\max$; async `Notification` is excluded from synchronous $L_{C_w}(t)$.
6. **Worked Example Verification ([worked_placement_example.md](file:///d:/CC%20Course%20Project/PRISM-SFC/docs/04_mathematical_model/worked_placement_example.md)):**
   - Placement A (`ORD->n1, INV->n2, PAY->n3`): CPU feasible ($2\le4, 2\le6, 2\le4$), $L = 28.7 + 47 = 75.7\text{ ms} > 50\text{ ms}$ (SLO infeasible).
   - Placement B (`ORD->n1, INV->n1, PAY->n3`): CPU feasible ($4\le4, 2\le4$), $L = 32.0 + 5 = 37.0\text{ ms} \le 50\text{ ms}$ (SLO feasible).
   - All hypothetical values remain clearly labeled.
