# Feasibility Validation Problem (Phase 5.5)

**Phase:** Phase 5.5 — OR-Tools Feasibility Validation and Bounded Repair  
**Status:** `DRAFT — AWAITING HUMAN REVIEW`

## 1. Validation vs. Repair Modes
- **Validation Mode:** Deterministic polynomial-time check of a proposed `CandidatePlacement` $x_{i,n}(t)$ without modifying it. Returns `FeasibilityResult(feasible, violations, diagnostics)`.
- **Repair Mode:** Triggered only when Validation Mode fails (and repair is enabled). Searches for a nearby feasible placement $x'_{i,n}(t)$ minimizing unnecessary changes $\sum_{i,n}|x'_{i,n} - x_{i,n}|$ within timeout $\tau_{\text{repair}}$, returning a transparent change report. If unrepairable or timed out, rejects safely.

## 2. Local vs. Coupled Global Checks
- **Local Node-Level Checks:** Assignment completeness, node eligibility $n \in N_i$, node availability $a_n(t)=1$, individual pod CPU/memory fit.
- **Coupled Global Checks:** Multi-pod node CPU/memory sums, shared-link aggregate bandwidth $B_l^{\text{used}}(t) \le \tilde{B}_l^{\text{avail}}(t)$, complete-chain SLOs $L_{C_w}(t) + \delta_w \le D_w^{\text{SLO}}$, and make-before-break migration headroom.
