# Resource and Network Constraints (Phase 3.5)

**Phase:** Phase 3.5 — Objective Functions and Constraints

---

## 1. Hard Constraints (Non-Negotiable)

1. **Single-Node Pod Assignment:**
   $$\sum_{n \in N_i} x_{i,n}(t) = 1 \quad \forall i \in V$$
2. **Node Availability:**
   $$x_{i,n}(t) \le a_n(t) \quad \forall i \in V,\; n \in N_i$$
3. **Node CPU Capacity:**
   $$\sum_{i \in V} d_i^{\text{cpu}} \, x_{i,n}(t) \le C_n^{\text{cpu}} \quad \forall n \in N$$
4. **Node Memory Capacity:**
   $$\sum_{i \in V} d_i^{\text{mem}} \, x_{i,n}(t) \le C_n^{\text{mem}} \quad \forall n \in N$$
5. **Link Bandwidth Capacity (Using Effective Forecast/Fallback $\tilde{B}_l^{\text{avail}}$):**
   $$\sum_{(i,j) \in E} \sum_{\substack{u \in N_i, v \in N_j \\ u \neq v,\; l \in P(u,v)}} b_{i,j}(t) \, z_{i,j,u,v}(t) \le \tilde{B}_l^{\text{avail}}(t) \quad \forall l \in L$$
6. **Link Availability:**
   $$z_{i,j,u,v}(t) \le \prod_{l \in P(u,v)} a_l(t) \quad \forall (i,j) \in E,\; u \neq v$$
7. **Complete-Chain SLO Feasibility:**
   $$L_{C_w}(t) \le D_w^{\text{SLO}} \quad \forall w \in W$$

---

## 2. Soft Objectives (Minimized Under Feasibility)
- Node CPU/memory load imbalance ($J_{\text{imb}}$), peak link congestion ($J_{\text{net}}$), and stateless migration overhead ($J_{\text{mig}}$).
