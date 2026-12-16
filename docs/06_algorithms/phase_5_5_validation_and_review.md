# Phase 5.5 Validation and Review

**Status:** `PHASE 5.5 — CORRECTED FEASIBILITY DESIGN COMPLETED, AWAITING HUMAN REVIEW`

## 1. Complexity & Solver Limitations
- **Validation Mode (Precomputed $P(u,v)$):** $O(|V| + |N| + |E||L| + |W|(|V| + |E|))$.
- **Shared-Link Bandwidth:** Corrected to residual-bandwidth form $B_l^{\text{existing}}(t) + B_l^{\text{cand}}(t) \le B_l^{\text{cap}} \iff B_l^{\text{cand}}(t) \le \tilde{B}_l^{\text{avail}}(t)$.
- **Repair / Exact CP-SAT:** Exponential worst-case complexity in $|V|, |N|$; practical for exact benchmarking on small/medium topologies (e.g., 5 nodes, 9 microservices) and bounded anytime repair within $\tau_{\text{repair}}$ on larger instances. Polynomial-time optimality or guaranteed repair within $\tau_{\text{repair}}$ is **not** claimed.

## 2. Unresolved Decisions (Deferred to Phase 6 Configs)
- Numerical repair timeout $\tau_{\text{repair}}$, SLO safety margin $\delta_w$, and migration hysteresis $\Delta_{\text{hyst}}$.
