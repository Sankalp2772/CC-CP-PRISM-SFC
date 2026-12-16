# Optimization Architecture Recommendation (Phase 3.6)

**Phase:** Phase 3.6 — Optimization Architecture

---

## 1. Recommended Research Architecture

1. **XGBoost (`src/prediction/`):** Forecasts short-horizon inter-node link latency and available bandwidth $(\hat{d}_l, \hat{B}_l^{\text{avail}})$ with stale-telemetry fallback.
2. **MAPPO (`src/agents/`):** Retained as the **primary RL scheduling candidate** (using action masking for node-level eligibility) and **explicitly benchmarked** against:
   - **Centralized RL** (e.g., single-agent PPO) to test whether multi-agent decomposition is justified,
   - **Heuristic network-aware baselines** (e.g., greedy complete-chain / `Diktyo`-style scoring), and
   - **Exact/bounded `OR-Tools` MILP** on small/medium instances to quantify optimality gaps.
3. **OR-Tools (`src/optimization/`):** Serves dual roles: (i) deterministic **feasibility validator / bounded repair** in the online hybrid loop, and (ii) **exact/bounded reference solver** for small-scale offline benchmarking.
4. **Orchestration Layer (`src/orchestration/`):** Applies validated placement and stateless migration decisions to `SimPy`.

## 2. Objective Hierarchy Confirmation
- **Priority 1:** Hard node, resource, availability, and link bandwidth constraints.
- **Priority 2:** Complete-chain and application SLO feasibility ($L_{C_w} \le D_w^{\text{SLO}}$).
- **Priority 3:** Efficiency objectives ($J_{\text{lat}}, J_{\text{imb}}, J_{\text{net}}, J_{\text{mig}}$) via **Constrained Optimization** (no arbitrary weights invented).
