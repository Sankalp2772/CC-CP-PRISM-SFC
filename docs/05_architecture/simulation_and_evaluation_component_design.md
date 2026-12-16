# Simulation and Evaluation Component Design (Phase 4.2)

## 1. SimPy Simulation & Evaluation Modules
- **SimPy Event Manager:** Advances discrete simulation clock `env.now` across arrivals, network updates, pod execution, and orchestration triggers.
- **Microservice Processing & Queueing:** Simulates per-pod CPU queueing $q_i(t)$ and processing $t_i^{\text{base}}/\mu_n$.
- **Network Delay Simulator:** Computes $d_{i,j}^{\text{comm}}(u,v,t)$ (`0` if $u=v$) and parallel branch synchronization ($\max$).
- **SLO & Experiment Metrics Evaluator:** Computes all 16 metrics (`metric_dictionary.md`), including empirical P95 latency, and archives configs, seeds, and results (`FR-14`).

## 2. Gymnasium RL Interaction
- **`reset(seed)`:** Initializes `SimPy` topology, DAG, workload generator, and returns initial `SchedulerObservation`.
- **`step(action)`:** Applies validated/repaired placement, advances `SimPy` by one orchestration interval, and returns `(next_obs, reward, terminated, truncated, info)`.
