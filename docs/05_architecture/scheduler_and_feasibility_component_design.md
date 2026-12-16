# Scheduler and Feasibility Component Design (Phase 4.2)

## 1. Common Scheduling Component
- **Unified Scheduler Interface:** Supports **MAPPO** (primary RL candidate), **Centralized RL** (single-agent PPO), **Network-Aware Heuristic Baselines**, and **Exact/Bounded OR-Tools Optimization Baseline**.
- **Fair Comparison Guarantee:** All schedulers consume identical `SchedulerObservation` + `ActionMask` and emit `CandidatePlacement` + decision metadata (`Scheduling Decision Time`, policy ID). MAPPO agent decomposition is deferred to Phase 5.

## 2. Feasibility and Optimization Component (`OR-Tools`)
- **Node-Level Action Masking:** Computes binary mask $M_{i,n}(t) \in \{0,1\}$ excluding unavailable/insufficient-capacity nodes before candidate generation.
- **Candidate Validation vs. Bounded Repair vs. Exact Optimization:**
  - *Candidate Validation:* Verifies Priority 1 (CPU, memory, availability, link bandwidth) and Priority 2 (complete-chain SLO $L_{C_w} + \delta_w \le D_w^{\text{SLO}}$) in polynomial time.
  - *Bounded Repair:* If validation fails, constructs a local `OR-Tools` MILP/CP-SAT model around the candidate with a strict timeout to find a nearby feasible placement.
  - *Exact Optimization:* Offline/small-scale `OR-Tools` solver computing optimality bounds.
- **Timeout / Solver Failure Handling:** On timeout or `INFEASIBLE`, emits `FeasibilityResult(feasible=False, reason=...)` triggering safe admission rejection without mutating running state.
