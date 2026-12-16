# Network Simulation Design (Phase 4.4)

## 1. Co-Located vs. Inter-Node Communication
- **Co-Located ($u = v$):** Zero inter-node delay ($d_{i,j}^{\text{comm}} = 0$) and zero link bandwidth consumed.
- **Inter-Node ($u \neq v$):** Traffic follows fixed shortest path $P(u, v) \subseteq L$ on $H=(N,L)$.

## 2. Bandwidth Sharing, Contention & Dynamic Conditions
- **Concurrent Flow Sharing:** Active flows sharing link $l \in P(u,v)$ aggregate into $B_l^{\text{used}}(t)$. Transmission delay is $s_{i,j} / \min_{l \in P(u,v)} B_l^{\text{avail}}(t)$, and congestion $\kappa_l(t)$ induces queuing delay $d_l^{\text{queue}}(t)$ as $\rho_l(t) \to 1$.
- **No Double-Counting:** Propagation delay $d_l^{\text{base}}$ and $d_l^{\text{queue}}(t)$ are summed once per traversed link $l \in P(u,v)$.
- **Dynamic Conditions & Failures:** Background traffic processes and scheduled link-failure events ($a_l(t)=0$) dynamically alter $B_l^{\text{avail}}(t)$ and $d_l^{\text{queue}}(t)$ over simulation time.
