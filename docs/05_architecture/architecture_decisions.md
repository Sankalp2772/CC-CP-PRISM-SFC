# Phase 4.1 Architecture Decisions Summary

**Phase:** Phase 4.1 — Overall Software Architecture and Component Design

---

## 1. Architectural Choices Confirmed (Aligned with `ADR-0001`–`ADR-0005`)
- **Simulation-First Core:** `SimPy` + `Gymnasium` decoupled from future `Kubernetes` adapter via an abstract Cluster Execution Interface.
- **Hybrid Feasibility Gate:** Action masking + `OR-Tools` deterministic validation and bounded repair, with safe admission rejection preserving running placements.
- **Dashboard Role:** `React + FastAPI` (`PROPOSED`) strictly for observing and controlling experiments, never replacing the scheduling engine.

## 2. Unresolved Decisions (Deferred to Phase 4.2+ Algorithm & Module Design)
1. **MAPPO Agent Decomposition:** Node/cluster-level vs. workflow/chain-level agents and centralized critic structure.
2. **XGBoost Configuration:** Exact feature window, forecast horizon, and staleness threshold.
3. **Repair Budget & Objective Weights:** Bounded repair timeout, Priority 3 weights, $\delta_w$, and $\Delta_{\text{hyst}}$.
