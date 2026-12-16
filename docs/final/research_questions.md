# PRISM-SFC — Research Questions & Evidence Status

| RQ | Status | Raw Evidence | Summary |
| --- | --- | --- | --- |
| RQ1 | Supported | `baseline_comparison.json`, `per_workflow_results.json` | `B4` (`17.96 ms`) < `B1` (`39.28 ms`) & `B2` (`62.91 ms`) |
| RQ2 | Supported | `baseline_comparison.json`, `workload_sweep.json` | `B4`/`B5` best; `B2` highest latency |
| RQ3 | Inconclusive | `baseline_comparison.json` | 15-ep `MAPPO_det` (`39.19 ms`) & `CentralizedPPO_det` (`54.38 ms`) > `B4` |
| RQ4 | Inconclusive | `forecasting_eval.json`, `forecasting_scheduling_ablation.json` | Persistence (`0.0` MAE) selected over XGBoost |
| RQ5 | Supported | `baseline_comparison.json`, `ablation_results.json` | CP-SAT repair elevated RL feasibility to `100%` |
| RQ6 | Supported | `migration_results.json` | Cooldown, no-op, and rollback verified |
| RQ7 | Supported | `scalability.json` | Validation `0.13–0.17 ms` up to 20 nodes |
| RQ8 | Partially supported | `robustness_results.json` | Node failure & infeasible fallback verified |
