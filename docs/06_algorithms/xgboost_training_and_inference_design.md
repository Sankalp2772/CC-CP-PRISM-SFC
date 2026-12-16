# XGBoost Training and Inference Design (Phase 5.1)

## 1. End-to-End Pipeline
1. **Historical Telemetry Collection & Cleaning:** Ingest `NetworkTelemetryRecord`s; drop/flag corrupted records.
2. **Missing-Value Handling:** Forward-fill within freshness bound; flag `stale_l=1` beyond bound.
3. **Feature Generation & Dataset Construction:** Build strictly causal lag/rolling features paired with target $(t + \Delta t)$.
4. **Temporal Train / Validation / Test Split:** Strict **chronological split** (e.g., earliest block train, middle block validation, final block unseen test)—never random shuffling, preventing temporal data leakage.
5. **XGBoost Training & Inference:** Train separate regressors for latency and available bandwidth; emit `NetworkForecast` with `forecast_ts`, `valid_until_ts`, `horizon_s`, `model_version`, `telemetry_version`, and `forecast_status`.
6. **Error Monitoring:** Track `Prediction MAE`, `Prediction RMSE`, and `Prediction Inference Latency` online.
