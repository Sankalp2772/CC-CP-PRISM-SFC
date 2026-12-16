# Phase 5.1–5.4 Algorithm Design Review

**Status:** `PHASE 5.1–5.4 — FINAL CORRECTED DRAFT COMPLETED, AWAITING HUMAN APPROVAL`

## 1. Corrections Applied
1. **Congestion & Link Utilization:** Clarified $\rho_l = 1 - B_l^{\text{avail}}/B_l^{\text{cap}}$ as link utilization/unavailable capacity fraction, distinct from congestion $\kappa_l$, throughput, and available bandwidth.
2. **Forecasting Target Semantics:** Distinguished available bandwidth ($B_l^{\text{avail}}$, `Mbps`) from measured throughput; specified `SimPy` label collection at $t+\Delta t$.
3. **MAPPO Action Space:** Clarified that policy factorization does not eliminate the $5^9$ joint action space; tractability relies on masking, shared observations, centralized critic, and `OR-Tools` validation.
4. **Agent Coordination:** Detailed simultaneous 9-agent execution, shared-service handling, and `OR-Tools` conflict resolution; preserved 5-agent per-node alternative.
5. **Benchmark Fairness:** Documented `OR-Tools` MILP instance-size/runtime limits and verified zero future-information leakage across all 8 baselines.
6. **Final Mathematical Consistency Audit:** Standardized $\rho_l(t) = 1 - B_l^{\text{avail}}(t)/B_l^{\text{cap}}$ as link utilization, defined congestion $\kappa_l(t) = d_l^{\text{queue}}(t)$ (`ms`) as measurable `SimPy` link queueing delay, and formalized overload behavior ($B_l^{\text{offered}} > B_l^{\text{cap}} \implies B_l^{\text{avail}} = 0$, excess queues).

## 2. Unresolved Decisions (Deferred to Phase 5.5 / Phase 6 Configs)
1. Final `XGBoost` hyperparameters, lag window, and forecast horizon $\Delta t$.
2. Final `MAPPO` hyperparameters (learning rate, clip $\epsilon$, GAE $\lambda$, entropy coefficient).
3. Numerical Priority 3 reward/objective weights, $\delta_w$, $\Delta_{\text{hyst}}$, and bounded repair timeout $\tau_{\text{repair}}$.
4. Training episode counts and simulation durations.
