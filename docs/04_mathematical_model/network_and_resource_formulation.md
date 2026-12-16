# Network and Resource Mathematical Model (Phase 3.3)

**Phase:** Phase 3.3 — Network and Resource Mathematical Model

---

## 1. Edge Infrastructure Sets ($N$)

Let $N = \{n_1, n_2, n_3, n_4, n_5\}$ be the set of 5 illustrative heterogeneous Kubernetes edge worker nodes (`edge-node-01` through `edge-node-05`). Each node $n \in N$ has:
- Total capacities $C_n^{\text{cpu}}, C_n^{\text{mem}}$ and available capacities $A_n^{\text{cpu}}(t), A_n^{\text{mem}}(t)$.
- Utilization: $U_n^{\text{cpu}}(t) = \frac{C_n^{\text{cpu}} - A_n^{\text{cpu}}(t)}{C_n^{\text{cpu}}}$, $U_n^{\text{mem}}(t) = \frac{C_n^{\text{mem}} - A_n^{\text{mem}}(t)}{C_n^{\text{mem}}}$.
- Availability $a_n(t) \in \{0, 1\}$ and relative processing factor $\mu_n > 0$.

---

## 2. Network Graph $H = (N, L)$ and Routing Assumption

- **Fixed Shortest-Path Routing Assumption:** Between any two distinct nodes $u \neq v \in N$, traffic follows a fixed shortest/minimum-latency path $P(u, v) \subseteq L$ (precomputed on $H$). For co-located pods ($u = v$), $P(u, u) = \emptyset$.
- **Intra-Node vs. Inter-Node Delay:**
  - If $u = v$ (intra-node): communication delay $d_{i,j}^{\text{comm}}(u, u, t) = 0$ (negligible loopback) and link bandwidth consumed is $0$.
  - If $u \neq v$ (inter-node): traffic traverses all links $l \in P(u, v)$. Total inter-node communication delay for edge $(i, j)$ is:
    $$d_{i,j}^{\text{comm}}(u, v, t) = \sum_{l \in P(u, v)} \left( d_l^{\text{base}} + d_l^{\text{queue}}(t) \right) + \frac{s_{i,j}}{\min_{l \in P(u, v)} \tilde{B}_l^{\text{avail}}(t)}$$
  - **Offered Traffic vs. Used & Available Bandwidth:** Let $B_l^{\text{offered}}(t)$ (`Mbps`) be total offered traffic on link $l$. Then $B_l^{\text{used}}(t) = \min(B_l^{\text{offered}}(t), B_l^{\text{cap}})$ and $B_l^{\text{avail}}(t) = \max(0, B_l^{\text{cap}} - B_l^{\text{offered}}(t))$. Under overload ($B_l^{\text{offered}}(t) > B_l^{\text{cap}}$), $B_l^{\text{avail}}(t) = 0$ and excess traffic queues in `SimPy`.
  - **Link Utilization ($\rho_l(t)$):** $\rho_l(t) = 1 - \frac{B_l^{\text{avail}}(t)}{B_l^{\text{cap}}} = \frac{B_l^{\text{used}}(t)}{B_l^{\text{cap}}} \in [0, 1]$ (distinct from delivered throughput).
  - **Network Congestion ($\kappa_l(t)$):** Defined measurably as link queueing delay $\kappa_l(t) = d_l^{\text{queue}}(t)$ (`ms`) observed from `SimPy` link queues (not assumed identical to utilization $\rho_l$).

---

## 3. Network Forecasting Integration (`ASM-03` Compliant)

Actual link states $(d_l(t), B_l^{\text{avail}}(t))$ are distinct from forecasted states $(\hat{d}_l(t), \hat{B}_l^{\text{avail}}(t))$ produced by `XGBoost` (proposed). Let $\text{stale}_l(t) \in \{0, 1\}$ indicate whether telemetry for link $l$ exceeds the freshness threshold:

$$\tilde{d}_l(t) = \begin{cases} \hat{d}_l(t) & \text{if } \text{stale}_l(t) = 0 \\ d_l^{\text{fallback}} & \text{if } \text{stale}_l(t) = 1 \end{cases}, \quad \tilde{B}_l^{\text{avail}}(t) = \begin{cases} \hat{B}_l^{\text{avail}}(t) & \text{if } \text{stale}_l(t) = 0 \\ B_l^{\text{fallback}} & \text{if } \text{stale}_l(t) = 1 \end{cases}$$

This ensures safe fallback without crashing or trusting stale forecasts.
