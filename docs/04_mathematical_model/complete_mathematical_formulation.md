# Complete Consolidated Mathematical Formulation

**Phase:** Phase 3.2–3.5 — Complete Mathematical System Formulation  
**Status:** `DRAFT — AWAITING HUMAN REVIEW`

---

## 1. Consolidated Problem Statement

At orchestration step $t$, given the E-commerce DAG $G=(V,E)$, workflows $W$, edge worker nodes $N$, network graph $H=(N,L)$, and effective network forecasts $(\tilde{d}_l(t), \tilde{B}_l^{\text{avail}}(t))$, find placement $x_{i,n}(t) \in \{0,1\}$ and linearized edge-pair variables $z_{i,j,u,v}(t) \in \{0,1\}$:

$$\min_{x(t),\, z(t)} \quad \mathcal{F}(x(t), z(t)) = \Big( J_{\text{lat}}(t),\; J_{\text{imb}}(t),\; J_{\text{net}}(t),\; J_{\text{mig}}(t) \Big)$$

*(implemented via constrained optimization with configurable Priority 3 weights $\alpha_k$, subject to all Priority 1 & Priority 2 hard constraints below)*

### Subject to Hard Constraints:
1. **Single-Node Assignment:** $\sum_{n \in N_i} x_{i,n}(t) = 1 \quad \forall i \in V$ *(every microservice pod is placed on exactly one eligible node)*.
2. **Node Availability:** $x_{i,n}(t) \le a_n(t) \quad \forall i \in V, n \in N_i$ *(pods cannot be placed on down nodes)*.
3. **CPU Capacity:** $\sum_{i \in V} d_i^{\text{cpu}} x_{i,n}(t) \le C_n^{\text{cpu}} \quad \forall n \in N$ *(node CPU is never exceeded)*.
4. **Memory Capacity:** $\sum_{i \in V} d_i^{\text{mem}} x_{i,n}(t) \le C_n^{\text{mem}} \quad \forall n \in N$ *(node memory is never exceeded)*.
5. **Edge-Pair Linearization:** $z_{i,j,u,v}(t) \le x_{i,u}(t)$, $z_{i,j,u,v}(t) \le x_{j,v}(t)$, $z_{i,j,u,v}(t) \ge x_{i,u}(t) + x_{j,v}(t) - 1$ *(links consecutive microservices to their host nodes)*.
6. **Link Bandwidth Capacity:** $\sum_{(i,j)\in E} \sum_{u \neq v, l \in P(u,v)} b_{i,j}(t) z_{i,j,u,v}(t) \le \tilde{B}_l^{\text{avail}}(t) \quad \forall l \in L$ *(no link oversubscription)*.
7. **Link Availability:** $z_{i,j,u,v}(t) \le \prod_{l \in P(u,v)} a_l(t)$ *(no routing over down links)*.
8. **Complete-Chain SLO Feasibility:** $L_{C_w}(t) \le D_w^{\text{SLO}} \quad \forall w \in W$ *(every workflow satisfies its end-to-end latency SLO)*.
9. **Migration Indicator:** $m_i(t) = \frac{1}{2}\sum_{n \in N_i} |x_{i,n}(t) - x_{i,n}^{\text{prev}}|$ *(tracks stateless pod migrations)*.

If no feasible solution exists, the request is **safely rejected** without mutating active cluster state.
