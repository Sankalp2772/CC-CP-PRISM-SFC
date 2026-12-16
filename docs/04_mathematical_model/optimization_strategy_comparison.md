# Optimization Strategy Comparison (Phase 3.6)

**Phase:** Phase 3.6 — Optimization Strategy

---

| Criterion | 1. Exact MILP (`OR-Tools`) | 2. Heuristic Network-Aware | 3. Centralized RL | 4. Cooperative MARL (`MAPPO`) | 5. Hybrid (RL + `OR-Tools` Validation) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Solution Quality** | Optimal (on small/medium instances) | Suboptimal / greedy | Near-optimal (after training) | Near-optimal; scales to distributed nodes | **Near-optimal + guaranteed valid** |
| **Feasibility Guarantees** | Exact (100%) | Depends on heuristic | None without masking/repair | None without masking/repair | **100% hard-constraint & SLO-gate** |
| **Decision Latency** | High (exponential worst-case) | Very low | Very low | Very low | **Low** (validation is fast) |
| **Scalability** | Poor for large $V, N$ | High | Moderate (action-space growth) | High (decentralized execution) | **High** |
| **Dynamic Adaptability** | Low (re-solves from scratch) | Reactive | High | High | **High** |
| **Training Complexity** | None | None | Moderate | Moderate–High (CTDE) | Moderate–High |
| **Explainability** | High | High | Low | Low | Moderate (explicit feasibility diagnostics) |
