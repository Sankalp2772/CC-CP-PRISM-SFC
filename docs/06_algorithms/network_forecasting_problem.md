# Network Forecasting Problem Definition (Phase 5.1)

**Phase:** Phase 5.1 — XGBoost Network Forecasting Design  
**Status:** `DRAFT — AWAITING HUMAN REVIEW`

## 1. Primary Prediction Targets & Semantics
1. **Inter-Node Network Latency ($\hat{d}_l(t + \Delta t)$, `ms`):** Forecasted link latency. Training labels are directly observed from `SimPy` / telemetry probes at $t + \Delta t$.
2. **Available Inter-Node Bandwidth ($\hat{B}_l^{\text{avail}}(t + \Delta t)$, `Mbps`):** Forecasted remaining usable link capacity ($B_l^{\text{cap}} - B_l^{\text{used}}(t+\Delta t)$), **distinct from measured throughput** (actual delivered traffic). Training labels are directly logged by `SimPy` / telemetry probes and feed directly into the link feasibility constraint $B_l^{\text{used}}(t) \le \tilde{B}_l^{\text{avail}}(t)$.

## 2. Congestion & Utilization Handling Recommendation
- **Distinction:** **Link Utilization** is $\rho_l = 1 - B_l^{\text{avail}} / B_l^{\text{cap}} \in [0,1]$, whereas **Network Congestion** is measurable link queueing delay $\kappa_l(t) = d_l^{\text{queue}}(t)$ (`ms`) from `SimPy`.
- **Recommendation:** Derive predicted link utilization $\hat{\rho}_l = 1 - \hat{B}_l^{\text{avail}} / B_l^{\text{cap}}$ from forecasted available bandwidth, while `XGBoost` forecasts total link latency $\hat{d}_l$ (`ms`, which includes propagation + queueing/congestion) and available bandwidth $\hat{B}_l^{\text{avail}}$ (`Mbps`).

## 3. Multi-Link & Horizon Strategy
- **Multi-Link Approach:** **Shared XGBoost model with link-specific features** (e.g., `base_latency_ms`, `bw_cap_mbps`, link ID encoding) is recommended over per-link models for a 5-node topology, pooling training samples across links while preserving link heterogeneity.
- **Forecast Horizon:** Configurable parameter $\Delta t$ aligned with `telemetry_sampling_interval` $\le \Delta t \approx$ `scheduling_interval` + `migration_duration`. Final $\Delta t$ is selected in experimental design.
