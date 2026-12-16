# RL Training and Evaluation Protocol (Phase 5.4)

- **Episode Generation:** `SimPy` + `Gymnasium` episodes with varying arrival rates $\lambda(t)$, burst schedules, and dynamic link conditions.
- **Strict Split:** Training episodes, held-out validation episodes (for checkpoint selection), and unseen test episodes use disjoint random seeds (`seed_workload`, `seed_network`, `seed_algo`).
- **Fairness:** All algorithms (MAPPO, Centralized RL, Heuristics, OR-Tools) are evaluated on identical unseen test scenarios and seeds. Final episode counts and training durations are deferred to Phase 6 experimental design.
