# Simulation-First Architecture (Phase 4.1)

**Phase:** Phase 4.1 — Simulation Architecture (`ADR-0003`)

---

## 1. SimPy Discrete-Event Execution

- **Time & Events:** `SimPy` Environment (`env.now`) advances discrete simulation time across four concurrent processes:
  1. **Workload Arrival Process:** Emits E-commerce DAG requests at $\lambda(t)$ with workflow mix $p_w(t)$.
  2. **Network Dynamics Process:** Updates link latencies, available bandwidths, and congestion states over time.
  3. **Pod Execution & Queueing Process:** Simulates per-pod CPU queueing $q_i(t)$, processing $t_i^{\text{base}}/\mu_n$, inter-node communication delay $d_{i,j}^{\text{comm}}$, and parallel branch synchronization ($\max$).
  4. **Orchestration & Telemetry Process:** Triggers periodic telemetry collection, `XGBoost` forecasting, scheduling/rescheduling, and migration overhead ($\tau_i^{\text{mig}}, b_i^{\text{mig}}$).
- **SLO & Metric Recording:** Every completed request logs $L_{\text{DAG}}(r)$ and chain latencies to compute all 16 metrics (`metric_dictionary.md`).

---

## 2. Gymnasium RL Environment Wrapper

- **`Gymnasium` Interface:** Wraps `SimPy` orchestration steps as standard `reset(seed=...)` and `step(action)` transitions:
  - **Observation:** `SchedulerObservation` (normalized node/link states, forecasts, active chain demands).
  - **Action:** `CandidatePlacement` (masked by node eligibility).
  - **Reward & Info:** Shaped from Priority 1–3 objectives and feasibility diagnostics.
- **Adapter Independence:** `SimPy` and `Gymnasium` have zero imports or dependencies on the future Kubernetes adapter.
