# PRISM-SFC Phase 6.10 — Evidence Audit (Completed)

**Status:** `EVIDENCE AUDIT — COMPLETE`

## 1. Research Questions (RQ1–RQ8)
- **RQ1 (Network/Chain-Aware vs. Resource-Only):** `experiments/phase_6_10/raw/baseline_comparison.json` & `per_workflow_results.json`. `B4_ChainAware` (`17.96 ms`, `6.81` reward) outperformed `B1` (`39.28 ms`) and `B2` (`62.91 ms`). **Supported.**
- **RQ2 (B1–B5 Comparison):** `baseline_comparison.json`, `workload_sweep.json`. **Supported.**
- **RQ3 (MAPPO / Centralized PPO vs. Heuristics):** `baseline_comparison.json`, `per_workflow_results.json`. Under 15 training episodes, `MAPPO_det` (`39.19 ms`) and `CentralizedPPO_det` (`54.38 ms`) did not beat `B4` (`17.96 ms`). **Rejected for 15-episode budget.**
- **RQ4 (Forecasting):** `forecasting_eval.json`, `forecasting_scheduling_ablation.json`. Persistence achieved `0.0` MAE/RMSE and was selected. **Inconclusive / persistence selected.**
- **RQ5 (Global Feasibility & CP-SAT Repair):** `baseline_comparison.json`, `ablation_results.json`. Elevated `MAPPO_det` (`88% -> 100%`) and `CentralizedPPO_det` (`80% -> 100%`). **Supported.**
- **RQ6 (Migration Trade-Offs):** `migration_results.json` (initial placement, no-op suppression, workload rescheduling, failed migration + rollback). **Supported.**
- **RQ7 (Scalability):** `scalability.json` (`5 / 10 / 20` nodes; validation `0.13–0.17 ms`). **Supported.**
- **RQ8 (Robustness):** `robustness_results.json` (node failure recovery, infeasible safe fallback). **Supported.**

## 2. Generated Artifacts
- **Plots:** `experiments/phase_6_10/plots/baseline_latency_comparison.png`, `scalability_validation_time.png`.
- **Raw JSONs:** `baseline_comparison.json`, `workload_sweep.json`, `forecasting_eval.json`, `scalability.json`, `per_workflow_results.json`, `migration_results.json`, `robustness_results.json`, `forecasting_scheduling_ablation.json`, `ablation_results.json`.
