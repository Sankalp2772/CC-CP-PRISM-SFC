# Objective Functions and Priority Hierarchy (Phase 3.5)

**Phase:** Phase 3.5 — Objective Functions and Constraints  
**Note:** Objective weights are **not** arbitrarily invented; they remain configurable experimental parameters.

---

## 1. Optimization Priority Hierarchy

1. **Priority 1 (Hard Feasibility):** Satisfy all node CPU/memory capacities, node/link availability, single-node pod assignment, and link bandwidth limits.
2. **Priority 2 (Primary Performance Requirement — SLOs):** Satisfy application and complete-chain SLOs ($L_{C_w}(t) \le D_w^{\text{SLO}}$). Infeasible requests are safely rejected rather than violating SLOs.
3. **Priority 3 (Secondary Efficiency Objectives):** Among feasible, SLO-compliant placements, jointly minimize:
   - Mean end-to-end chain latency: $J_{\text{lat}}(t) = \sum_{w \in W} p_w(t) L_{C_w}(t)$
   - Node resource load imbalance: $J_{\text{imb}}(t) = \text{Var}_{n \in N}(U_n^{\text{cpu}}(t)) + \text{Var}_{n \in N}(U_n^{\text{mem}}(t))$
   - Network bandwidth utilization / congestion: $J_{\text{net}}(t) = \max_{l \in L} \rho_l(t)$
   - Stateless migration overhead: $J_{\text{mig}}(t) = \sum_{i \in V} c_i^{\text{mig}} \, m_i(t)$

---

## 2. Comparison of Multi-Objective Approaches & Recommendation

| Approach | Suitability | Trade-offs |
| :--- | :--- | :--- |
| **Lexicographic Optimization** | Strictly enforces Priority 1 $\succ$ Priority 2 $\succ$ Priority 3 | Guarantees SLOs cannot be traded off for lower CPU/migration cost; computationally heavier if solved in multiple exact passes. |
| **Weighted Multi-Objective** | Combines all terms into $\sum_k \alpha_k J_k$ | Risks violating SLOs if weights $\alpha_k$ are poorly tuned. |
| **Constrained ($\varepsilon$-Constrained) Optimization** | Enforces Priority 1 & 2 as **hard constraints**, optimizes Priority 3 | Cleanly separates hard feasibility/SLOs from efficiency trade-offs. |

**Recommendation:** Adopt **Constrained Optimization** (enforcing Priority 1 resource/network invariants and Priority 2 SLO feasibility as hard constraints, while optimizing Priority 3 efficiency objectives). If no feasible placement exists, trigger **safe admission rejection** rather than relaxing hard constraints.
