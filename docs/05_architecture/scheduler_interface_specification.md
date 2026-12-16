# Scheduler Interface Specification (Phase 4.2)

**Purpose:** Common conceptual contract enabling fair, apples-to-apples comparison across **MAPPO**, **Centralized RL**, **Network-Aware Heuristics**, and **Exact/Bounded OR-Tools**.

| Contract Element | Specification |
| :--- | :--- |
| **Observation Input** | `SchedulerObservation`: normalized node capacities/utilization, link latencies/bandwidths, `NetworkForecast`, active/pending `MicroserviceChain` demands, and `state_version`. |
| **Available Actions** | Discrete assignment of each microservice pod $i \in V$ to an eligible edge worker node $n \in N_i$. |
| **Action-Mask Input** | Binary tensor $M_{i,n}(t) \in \{0,1\}$ excluding unavailable or capacity-insufficient nodes. |
| **Candidate Placement Output** | `CandidatePlacement`: proposed mapping $x_{i,n}(t)$ across all microservices in the request/DAG. |
| **Decision Metadata** | `policy_id`, `decision_time_ms` (Scheduling Decision Time), `seed`, and optional action log-probabilities/values. |
| **Execution Feedback** | Post-step `FeasibilityResult`, realized reward, SLO violation flags, and migration overhead. |
| **Error Response** | Malformed or masked-violating output triggers `INVALID_CANDIDATE` $\rightarrow$ OR-Tools repair or safe rejection. |
