# XGBoost Feature Engineering (Phase 5.1)

| Feature Category | Candidate Features | Purpose / Rationale |
| :--- | :--- | :--- |
| **Direct Telemetry** | Current link latency $d_l(t)$, available bandwidth $B_l^{\text{avail}}(t)$, bandwidth utilization $\rho_l(t)$, congestion $\kappa_l(t)$, link availability $a_l(t)$ | Captures instantaneous link state. |
| **Temporal Lags & Rolling Stats** | Lagged latency/bandwidth ($t-1, \dots, t-k$), rolling moving average, rolling variance, short-term trend/slope | Captures burst momentum and link degradation trajectory. |
| **Workload Context** | Recent arrival rate $\lambda(t)$, active concurrent requests, aggregate edge traffic $b_{i,j}(t)$ | Anticipates traffic-induced link saturation. |
| **Historical Prediction Errors** | Recent rolling residual $e_l(t-1) = y_l(t-1) - \hat{y}_l(t-1)$ | Signals regime shifts or model drift. |
| **Static Link Context** | Base latency $d_l^{\text{base}}$, capacity $B_l^{\text{cap}}$ | Enables shared multi-link model generalization. |

**Leakage Prevention:** All features are computed strictly from observations at $\le t$; future telemetry ($> t$) is never included.
