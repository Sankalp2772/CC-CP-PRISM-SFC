# SLO Constraints (Phase 3.5)

**Phase:** Phase 3.5 — Objective Functions and Constraints  
**Note:** Numerical SLO thresholds $D_w^{\text{SLO}}$ are configurable experimental design parameters.

---

## 1. Workflow-Specific SLO Feasibility and Violation

For each workflow $w \in W$, let $D_w^{\text{SLO}} > 0$ (`ms`) be its maximum acceptable end-to-end chain latency:

- **Pre-Admission SLO Feasibility:** A candidate placement is SLO-feasible for workflow $w$ iff:
  $$L_{C_w}(t) \le D_w^{\text{SLO}} \quad \forall w \in W$$
- **Runtime SLO Violation Indicator:** An admitted request $r$ of workflow $w$ violates its SLO iff $L_{\text{DAG}}(r) > D_w^{\text{SLO}}$.
- **SLO-First Admission Policy:** Request acceptance ratio is never maximized by admitting requests that violate $L_{C_w}(t) \le D_w^{\text{SLO}}$ or hard node/link capacities. If no feasible placement exists, the request is safely rejected ($y_w(t) = 0$) without mutating active cluster allocations.
