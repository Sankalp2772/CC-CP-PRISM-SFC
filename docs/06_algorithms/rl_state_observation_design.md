# RL State and Observation Design (Phase 5.4)

**Rule:** No inaccessible future information is exposed to the agent; all network forecasts come strictly from `XGBoost` (`NetworkForecast`) with freshness flags.

| Category | Observation Features (Normalized to $[0,1]$ or bounded) |
| :--- | :--- |
| **Infrastructure** | Node CPU capacity & availability, memory capacity & availability, node utilization, node availability $a_n(t)$. |
| **Network** | Current link latency $d_l(t)$, available bandwidth $B_l^{\text{avail}}(t)$, link utilization $\rho_l(t)$, predicted latency $\hat{d}_l$, predicted bandwidth $\hat{B}_l^{\text{avail}}$, forecast freshness (`stale_l`). |
| **Application** | Microservice ID embedding, CPU/memory demands $(d_i^{\text{cpu}}, d_i^{\text{mem}})$, DAG neighbor dependencies, chain membership, workflow importance $p_w(t)$. |
| **Workload** | External arrival rate $\lambda(t)$, active concurrent requests, pod queue lengths $q_i(t)$, invocation rates $\lambda_i(t)$. |
| **Placement** | Current placement $x_{i,n}(t)$, previous placement $x_{i,n}^{\text{prev}}$, current chain latency estimate $L_{C_w}(t)$, SLO slack $(D_w^{\text{SLO}} - L_{C_w}(t))$. |
