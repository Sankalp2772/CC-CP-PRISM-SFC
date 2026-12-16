# Feasibility Enforcement Strategy (Phase 3.6)

**Phase:** Phase 3.6 — Feasibility Enforcement and Optimization Strategy  
**Status:** `DRAFT — AWAITING HUMAN REVIEW`

---

## 1. Feasibility Categories

| Category | Hard/Soft | Definition & Validity Condition |
| :--- | :---: | :--- |
| **1. Node Resource Feasibility** | Hard | $\sum_i d_i^{\text{cpu}} x_{i,n}(t) \le C_n^{\text{cpu}}$ and $\sum_i d_i^{\text{mem}} x_{i,n}(t) \le C_n^{\text{mem}}$ for all $n \in N$. |
| **2. Node Availability Feasibility** | Hard | $x_{i,n}(t) \le a_n(t)$ and $n \in N_i$ for all $i \in V$. |
| **3. Network Bandwidth Feasibility** | Hard | Aggregate link traffic $B_l^{\text{used}}(t) \le \tilde{B}_l^{\text{avail}}(t)$ for all $l \in L$. |
| **4. Network Link Availability** | Hard | $z_{i,j,u,v}(t) \le \prod_{l \in P(u,v)} a_l(t)$ for all $(i,j) \in E, u \neq v$. |
| **5. Complete-Chain SLO Feasibility** | Hard (Pre-Admission) | $L_{C_w}(t) \le D_w^{\text{SLO}}$ across complete workflows $w \in W$, including shared links/services. |
| **6. Migration Feasibility** | Hard | Temporary migration resource/bandwidth overhead does not violate node/link capacities, and net-benefit condition holds. |
| **7. Overall Placement Feasibility** | Hard | Conjunction of Categories 1–6; Priority 3 efficiency objectives ($J_{\text{lat}}, J_{\text{imb}}, J_{\text{net}}, J_{\text{mig}}$) may be traded off only *within* this feasible set. |

---

## 2. Comparison of Feasibility Enforcement Approaches

| Criterion | A. Action Masking | B. OR-Tools Validation / Repair | C. Hybrid Enforcement (Recommended) |
| :--- | :--- | :--- | :--- |
| **Constraint Guarantees** | Guarantees per-step node CPU/mem/availability; **cannot** alone guarantee coupled complete-chain SLOs or shared-link bandwidth. | Guarantees all hard constraints via exact validation/repair. | **Highest:** Masking prunes invalid nodes; OR-Tools validates/repairs complete-chain & link constraints. |
| **Computational Overhead** | Very low ($O(|N|)$ per step). | Moderate–High if solving from scratch; low for validation-only. | Low–Moderate (masking shrinks search space; OR-Tools runs only for validation or targeted repair). |
| **Scalability** | High. | Limited for full MILP repair on large topologies. | High (bounded repair fallback + safe rejection). |
| **Dynamic Workloads & MAPPO** | Native to MAPPO rollouts. | Decoupled from policy gradient unless wrapped. | Fully compatible with MAPPO/RL candidate generation. |
| **Complete-Chain SLOs** | Weak (post-hoc without full-chain lookahead). | Strong (evaluates full $L_{C_w}$). | Strong. |
| **Risk of Rejecting Feasible Plans** | Low. | Very low (exact). | Very low. |
| **Implementation Complexity** | Low. | Moderate. | Moderate–High. |

**Recommendation:** Adopt **Hybrid Feasibility Enforcement (C)**: use **action masking** during RL/scheduler rollouts for node-level eligibility/capacity, followed by **OR-Tools deterministic validation** (and bounded repair) for complete-chain SLO and shared-link bandwidth feasibility. Note the distinction: *validation* checks a proposed $(x, z)$ in polynomial time, whereas *repair* searches for a nearby feasible $(x', z')$ when the proposal fails.
