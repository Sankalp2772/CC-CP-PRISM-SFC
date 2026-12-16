# Network-Aware Greedy Algorithm (Phase 5.2)

- **Objective:** Local network-aware placement baseline (`B3`).
- **Mechanism:** Iterates over microservices in hybrid topological/degree order. For microservice $i$, evaluates each masked eligible node $n \in N_i$ by summing current communication latency $\sum_{(j,i)\in E_{\text{placed}}} d_{j,i}^{\text{comm}}(u_j, n, t)$ to already-placed neighbors, selecting $\arg\min_n$.
- **Limitation:** Greedy local choice; cannot anticipate downstream hops or global shared-link saturation.
