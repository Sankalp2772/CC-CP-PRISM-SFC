# OR-Tools Solver Selection (Phase 5.5)

## 1. CP-SAT vs. MILP Evaluation
- **OR-Tools CP-SAT:** Native integer/boolean variables ($x_{i,n}, z_{i,j,u,v}$), `AddMaxEquality` for parallel branch synchronization $\max(L_{B_1}, L_{B_2})$, `AddMultiplicationEquality` / boolean `AND` for edge-pair linearization, and strong anytime feasible-solution finding under strict timeout $\tau_{\text{repair}}$.
- **OR-Tools MILP (SCIP/CBC):** Strong for pure linear programs, but requires manual big-M linearization for $\max$ parallel synchronization and nonlinear transmission terms.

## 2. Recommendation
- **Primary Solver:** **OR-Tools CP-SAT** (with scaled integer representation in `ms`/`KB`/`kbps` for latency, memory, and bandwidth) for both **bounded repair** and **small/medium exact benchmarking**.
- **External / Deterministic Validation:** `CandidatePlacement` validation itself does **not** require invoking CP-SAT—it runs directly in deterministic Python/NumPy in $O(|V||N| + |E||L|)$ time, reserving CP-SAT for repair and exact bounds.
