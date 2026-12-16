# Simulation Reproducibility Design (Phase 4.4)

- **Seed Hierarchy:** Independent deterministic seeds for **Workload** (`seed_workload`), **Network Dynamics** (`seed_network`), and **Algorithm/RL** (`seed_algo`), enabling identical workload/topology replay across different schedulers.
- **Simulation Windows:** Configurable `warm_up_duration` (excluded from SLO metrics) followed by `measurement_duration` (durations deferred to experimental design).
- **Repeated Runs & Provenance:** Every run logs `run_id`, all 3 seeds, config hash, software versions, event logs, and all 16 metrics (`FR-14`).
