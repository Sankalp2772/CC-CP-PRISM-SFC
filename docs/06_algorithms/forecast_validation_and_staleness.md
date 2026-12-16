# Forecast Validation, Uncertainty, and Staleness (Phase 5.1)

## 1. Fallback & Edge-Case Behavior
- **Stale / Missing Telemetry (`stale_l == 1`) or Predictor Unavailable:** Switch to conservative baseline $(\tilde{d}_l, \tilde{B}_l^{\text{avail}}) = (d_l^{\text{fallback}}, B_l^{\text{fallback}})$ and set `fallback_used = true`.
- **Newly Created Link:** Use static $(d_l^{\text{base}}, B_l^{\text{cap}})$ until minimum history window is populated.
- **Link Failure (`a_l(t) == 0`):** Bypass forecasting; mark link unavailable ($\tilde{B}_l^{\text{avail}} = 0$).
- **Increasing Prediction Error:** Ordinary XGBoost does **not** automatically provide calibrated prediction intervals; therefore, rising MAE/RMSE triggers widening the scheduling-time SLO safety margin $\delta_w$.

## 2. Evaluation Metrics
- **MAE & RMSE:** Computed separately for latency (`ms`) and available bandwidth (`Mbps`).
- **Why MAPE Is Unsuitable:** MAPE divides by target $y_l$ and explodes or becomes undefined when available bandwidth approaches $0$ during severe congestion.
- **Operational Metrics:** `Prediction Inference Latency` (`ms`) and `Forecast Freshness` (`now - forecast_ts`).
