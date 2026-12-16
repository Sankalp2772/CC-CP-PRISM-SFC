# MAPPO and Heuristic Feasibility Integration (Phase 5.5)

1. **Action Masking (Preliminary Filter):** Prunes unavailable/insufficient-capacity nodes per agent $i$; does **not** guarantee coupled link bandwidth or complete-chain SLOs.
2. **Candidate Validation & Repair:** All schedulers (MAPPO, Centralized PPO, B1–B5) pass `CandidatePlacement` to `OR-Tools` validation/repair before commit.
3. **MAPPO Training Feedback:** When MAPPO proposes an infeasible joint placement:
   - The invalid placement is **never** committed.
   - `info["repaired"]` and `info["rejected"]` flags are returned, and the RL reward reflects the realized post-validation outcome (plus a bounded repair/rejection penalty signal) so the policy learns to propose feasible placements natively over time.
