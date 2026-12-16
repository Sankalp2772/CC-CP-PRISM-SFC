# Infrastructure and Network Component Design (Phase 4.2)

## 1. Infrastructure & Network State Manager
- **Edge-Node Registry:** Maintains heterogeneous Kubernetes edge worker nodes $N$ ($C_n^{\text{cpu}}, C_n^{\text{mem}}, \mu_n, a_n(t)$).
- **Node CPU & Memory State:** Tracks allocated vs. available $(A_n^{\text{cpu}}(t), A_n^{\text{mem}}(t))$ per node.
- **Pod-to-Node Placement Registry:** Tracks current `PodPlacementState` ($x_{i,n}(t)$) and previous placement ($x_{i,n}^{\text{prev}}$).
- **Network Topology Graph:** Maintains $H=(N,L)$ (`NetworkX`) and precomputed shortest paths $P(u,v)$ for $u \neq v$.
- **Link Latency, Bandwidth & Congestion State:** Tracks $d_l^{\text{base}}, d_l^{\text{queue}}(t), B_l^{\text{cap}}, B_l^{\text{avail}}(t), \rho_l(t), a_l(t)$.
- **Current & Predicted Network-State Storage:** Stores observed states separately from forecasted $(\hat{d}_l, \hat{B}_l^{\text{avail}})$ with version/timestamp tags.
- **Snapshot Consistency:** Provides immutable point-in-time `InfrastructureState` snapshots to the scheduler and feasibility engine; mutations occur only through committed `PlacementDecision` or `MigrationPlan` updates.
