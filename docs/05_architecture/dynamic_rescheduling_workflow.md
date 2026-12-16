# Dynamic Rescheduling Workflow (Phase 4.3)

## 1. Rescheduling Triggers
Rescheduling evaluation is triggered by:
- **Network Congestion / Predicted Latency Degradation:** Link $\rho_l(t)$ or forecasted $\hat{d}_l(t)$ threatens $L_{C_w} > D_w^{\text{SLO}}$.
- **CPU / Memory Pressure:** Node utilization approaches saturation, inflating pod queueing $q_i(t)$.
- **Node or Link Failure:** $a_n(t)=0$ or $a_l(t)=0$ impacting active pods/chains.
- **Repeated SLO Violations / Workload Changes:** Sustained $L_{\text{DAG}}(r) > D_w^{\text{SLO}}$ or burst arrivals $\lambda(t)$.

## 2. Anti-Oscillation & Stability Controls
1. **Stale Telemetry Suppression:** If `stale_l(t) == 1`, non-critical rescheduling is suppressed.
2. **Hysteresis & Migration Cost Gate:** Candidate rescheduling is accepted **only** if hard constraints are violated **or** predicted chain latency improvement exceeds $\sum_i c_i^{\text{mig}} m_i(t) + \Delta_{\text{hyst}}$.
3. **Cooldown / No-Op Default:** If no candidate passes the net-benefit gate, the orchestrator emits a no-op and preserves the current placement.
