# PRISM-SFC Phase 6.10 — Statistical Analysis

**Paired Comparisons (`n = 5` seeds, `t_{0.975, df=4} = 2.776`):**
- **`MAPPO_det` vs. `B4` (Mean Latency ms):** `mean_diff = +21.23 ms`, `std_diff = 17.11 ms`, `95% CI = [-0.01, +42.47] ms`.
- **`MAPPO_det` vs. `CentralizedPPO_det` (Mean Latency ms):** `mean_diff = -15.19 ms`, `std_diff = 21.53 ms`, `95% CI = [-41.92, +11.54] ms`.
- **Interpretation:** With `n = 5` seeds and 15 RL training episodes, 95% confidence intervals cross zero; findings are descriptive and do not claim statistical significance over `B4` or between RL variants without larger training/seed budgets.
