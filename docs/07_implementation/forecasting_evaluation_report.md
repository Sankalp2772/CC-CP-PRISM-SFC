# Forecasting Evaluation Report (Phase 6.2 — Dynamic Validation)

**Status:** `PHASE 6.2 — FORECASTING IMPLEMENTATION AND DYNAMIC VALIDATION APPROVED`

## 1. Controlled Simulation Scenarios (`duration_s=30.0`, `sampling=0.5s`, `horizon=1.0s`, `seeds=42/101`)
- **Purged Chronological Splits:** `train: 185`, `val: 29`, `test: 42` (`[24.5s, 28.5s]`) — zero target-timestamp overlap across partitions.

## 2. Per-Scenario Results (Held-Out Test Set)

| Scenario | Target | XGBoost MAE / RMSE | Persistence MAE / RMSE | Val-Selected Predictor |
| :--- | :--- | :---: | :---: | :---: |
| **Stationary** (`25 rps`) | Latency (`ms`) | **0.757 / 2.309** | 1.108 / 3.319 | `persistence` |
| **Stationary** (`25 rps`) | Avail BW (`Mbps`) | 0.706 / 0.749 | **0.000 / 0.000** | `persistence` |
| **Variable Ramp** (`10→55→10 rps`) | Latency (`ms`) | 0.273 / 0.919 | **0.180 / 0.845** | `persistence` |
| **Variable Ramp** (`10→55→10 rps`) | Avail BW (`Mbps`) | 1.803 / 2.186 | **0.702 / 0.943** | `persistence` |
| **Bursty** (`15↔90 rps`) | Latency (`ms`) | 0.298 / **0.598** | **0.172** / 0.615 | `persistence` |
| **Bursty** (`15↔90 rps`) | Avail BW (`Mbps`) | 10.789 / 29.871 | **8.557 / 16.600** | `persistence` |

- **Inference Latency:** `0.018–0.026 ms/sample`.
- **Conclusion:** On short 30s runs (`185` training samples), `select_best_predictors()` honestly retains `persistence` when it outperforms `XGBoost` on validation MAE, rather than forcing `XGBoost` without evidence.
