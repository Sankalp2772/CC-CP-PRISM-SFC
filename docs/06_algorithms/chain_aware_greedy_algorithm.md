# Chain-Aware Greedy Algorithm (Phase 5.2)

- **Objective:** Complete-chain latency baseline (`B4`) using current observed network state.
- **Mechanism:** Evaluates candidate node $n \in N_i$ by computing the resulting complete-chain latency $L_{C_w}(t)$ across all workflows $w$ containing $i$ (using $\max$ at parallel branches and excluding async `Notification`), selecting the feasible node minimizing weighted chain latency.
- **Limitation:** Reactive to current telemetry; susceptible to transient congestion spikes.
