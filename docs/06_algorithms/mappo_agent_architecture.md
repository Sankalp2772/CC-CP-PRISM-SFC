# MAPPO Agent Architecture (Phase 5.3)

## 1. Centralized Training with Decentralized Execution (CTDE)
- **Actor Networks ($\pi_\theta$):** Each microservice agent $i \in V$ receives a local/chain-contextualized observation and `ActionMask` $M_{i,n}(t)$, outputting a categorical distribution over eligible edge worker nodes $N_i$.
- **Parameter Sharing:** Actors may share network weights conditioned on a one-hot/learned microservice ID embedding to improve sample efficiency across the 9 microservices.
- **Centralized Critic ($V_\phi$):** During training, the critic observes the **global state** (all node CPU/memory, all link latencies/bandwidths, all `XGBoost` forecasts, and all active chains), accurately attributing global SLO and congestion credit.
- **Execution Mode (Simultaneous CTDE):** All 9 microservice agents act **simultaneously** at each orchestration step given the shared `SchedulerObservation` and `ActionMask` (avoiding the $9\times$ step-latency overhead of sequential rollouts).
- **Per-Agent Observation, Decision & Feedback:** Each agent $i$ observes global node/link/forecast context plus its own microservice ID, demands, and chain slack; decides a 5-choice node assignment $a_i$; and receives shared global SLO/efficiency reward plus `OR-Tools` feasibility diagnostics.
