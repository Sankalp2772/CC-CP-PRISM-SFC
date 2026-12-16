# Scheduler Selection and Execution Interface (Phase 5.6)

- **Operational Candidates:** `MAPPO` (primary RL candidate) and `Centralized PPO` (single-agent RL comparison), plus `B5` (Predictive Heuristic).
- **Evaluation Baselines:** `B1` (First Fit), `B2` (Best Fit), `B3` (Network-Aware Greedy), `B4` (Chain-Aware Greedy), and `OR-Tools CP-SAT` (exact/bounded benchmark on small/medium instances).
- **Fairness Guarantee:** All 8 schedulers implement `scheduler_interface_specification.md`, receive identical `SchedulerObservation` + `ActionMask` (no future leakage), and pass through the same `OR-Tools` validation/repair gate. No superiority claim is made before experiments.
