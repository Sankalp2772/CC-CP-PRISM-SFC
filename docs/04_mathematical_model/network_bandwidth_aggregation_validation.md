# Network Bandwidth Aggregation Validation (Part D)

**Phase:** Phase 3.6–3.7 — Network Bandwidth Validation

---

## 1. Aggregate Link Traffic Verification

For every dependency edge $(i, j) \in E$, aggregate invocation rate across all concurrent workflows is:

$$\lambda_{i,j}(t) = \lambda(t) \sum_{w \in W} p_w(t) \, \pi_{i,j}^w$$

and edge bandwidth demand is $b_{i,j}(t) = \lambda_{i,j}(t) \cdot s_{i,j}$ (`Mbps`). When $i$ is placed on $u$ and $j$ on $v$ ($u \neq v$), $b_{i,j}(t)$ is added to every link $l \in P(u, v)$:

$$B_l^{\text{used}}(t) = \sum_{(i,j) \in E} \sum_{\substack{u \in N_i, v \in N_j \\ u \neq v,\; l \in P(u,v)}} b_{i,j}(t) \, z_{i,j,u,v}(t) \le \tilde{B}_l^{\text{avail}}(t)$$

- **No Double-Counting:** Shared edges (e.g., `GW -> AUTH`) are aggregated once via $\lambda_{i,j}(t)$, not summed separately per workflow.
- **Latency vs. Bandwidth:** Link bandwidth $B_l^{\text{used}}$ governs transmission delay ($s_{i,j} / \tilde{B}_l^{\text{avail}}$) and congestion $\kappa_l(t)$, while propagation delay $d_l^{\text{base}}$ is counted once per traversed link $l \in P(u,v)$.
