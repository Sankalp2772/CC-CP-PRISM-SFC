# Gymnasium Environment Design (Phase 4.4)

**Purpose:** Exposes the `SimPy` simulation uniformly to **MAPPO**, **Centralized RL**, **Heuristic Baselines**, and **OR-Tools**.

## 1. Conceptual Spaces
- **Observation Space:** Normalized `SchedulerObservation` containing node CPU/memory states, current & previous pod placements, link latencies/bandwidths, `XGBoost` forecasts, workload state, active chain demands, and current SLO risk.
- **Action Space:** Discrete pod-to-node assignment $x_{i,n}(t)$ for target microservices, constrained by binary `ActionMask` $M_{i,n}(t)$ excluding unavailable/capacity-insufficient nodes.
- **Reward / Optimization Feedback:** Conceptual function of Priority 1–3 objectives: penalizes SLO violations and infeasibility/repair triggers, and rewards lower end-to-end chain latency, balanced node utilization, lower network congestion, and minimal migration cost (numerical weights deferred).

## 2. `reset()` and `step()`
- **`reset(seed)`:** Resets `SimPy` clock, topology, and seeded workload/network generators; returns initial `SchedulerObservation`.
- **`step(action)`:** Passes `CandidatePlacement` through `OR-Tools` validation/repair, executes one `SimPy` orchestration interval, and returns `(next_obs, reward, terminated, truncated, info)`.
