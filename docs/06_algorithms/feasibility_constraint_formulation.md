# Feasibility Constraint Formulation (Phase 5.5)

## 1. Decision Variables (CP-SAT Scaled Integer / Boolean)
- $x_{i,n} \in \{0, 1\}$ for $i \in V, n \in N_i$.
- $z_{i,j,u,v} \in \{0, 1\}$ for $(i,j) \in E, u \in N_i, v \in N_j$: linearized via $z_{i,j,u,v} \le x_{i,u}$, $z_{i,j,u,v} \le x_{j,v}$, $z_{i,j,u,v} \ge x_{i,u} + x_{j,v} - 1$.

## 2. Hard Constraints
1. **Assignment & Availability:** $\sum_{n \in N_i} x_{i,n} = 1$ and $x_{i,n} \le a_n(t)$.
2. **Node CPU & Memory:** $\sum_{i \in V} d_i^{\text{cpu}} x_{i,n} \le C_n^{\text{cpu}}$ and $\sum_{i \in V} d_i^{\text{mem}} x_{i,n} \le C_n^{\text{mem}}$.
3. **Shared-Link Bandwidth (Residual-Bandwidth Formulation):** Let $B_l^{\text{existing}}(t)$ be existing traffic on link $l$ and $B_l^{\text{cand}}(t) = \sum_{(i,j)\in E} \sum_{u \neq v, l \in P(u,v)} b_{i,j}(t) z_{i,j,u,v}$ be the candidate's incremental traffic. Enforce:
   $$B_l^{\text{existing}}(t) + B_l^{\text{cand}}(t) \le B_l^{\text{cap}} \quad \Longleftrightarrow \quad B_l^{\text{cand}}(t) \le \tilde{B}_l^{\text{avail}}(t)$$
   where $\tilde{B}_l^{\text{avail}}(t)$ is the effective residual bandwidth (forecasted or conservative fallback if stale), and $z_{i,j,u,v} \le \prod_{l \in P(u,v)} a_l(t)$.
4. **Parallel Branch Synchronization:** Modeled in CP-SAT via `AddMaxEquality(L_sync, [L_branch1, L_branch2])` (not summed).
5. **Conservative SLO Gate:** $L_{C_w}(t) + \delta_w \le D_w^{\text{SLO}} \quad \forall w \in W$.
6. **Transmission Delay Linearization:** Precompute $d_{i,j}^{\text{comm}}(u,v,t)$ constants per $(i,j,u,v)$ using $\tilde{B}_l^{\text{avail}}(t)$ so $D_{i,j}^{\text{comm}} = \sum_{u,v} z_{i,j,u,v} d_{i,j}^{\text{comm}}(u,v,t)$ is strictly linear.
