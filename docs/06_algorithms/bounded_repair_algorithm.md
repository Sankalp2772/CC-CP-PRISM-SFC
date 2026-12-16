# Bounded Repair Algorithm (Phase 5.5)

## 1. Repair Procedure
1. **Trigger:** Called only when `CandidatePlacementValidation` returns `feasible=False`.
2. **Build CP-SAT Model:** Add hard constraints, set $x^{\text{cand}}$ as search hint, and set objective to minimize placement changes.
3. **Solve with Budget:** Run CP-SAT with `max_time_in_seconds = tau_repair` and bounded retry limit.
4. **Outcome Handling:**
   - `OPTIMAL` / `FEASIBLE`: Return repaired placement + transparent diff report (`changed_microservices`).
   - `INFEASIBLE` / `MODEL_INVALID` / `UNKNOWN` (timeout): Return `REJECTED` (`REPAIR_FAILED_OR_TIMEOUT`).

## 2. Behavior Under Specific Failure Scenarios
- **Single-pod overflow / multi-pod contention:** Moves conflicting pod(s) to eligible nodes with spare capacity.
- **Shared-link bandwidth insufficient:** Co-locates high-traffic neighbors ($u=v \implies 0$ link BW) or reroutes onto uncongested links.
- **Chain SLO violated despite eligible nodes:** Co-locates critical-path microservices to eliminate inter-node latency.
- **Node becomes unavailable ($a_n=0$):** Forces reassignment away from $n$; if no feasible placement exists, rejects safely.
