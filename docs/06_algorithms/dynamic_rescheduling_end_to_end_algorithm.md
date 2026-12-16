# Dynamic Rescheduling End-to-End Algorithm (Phase 5.6)

- **Triggers:** Network latency degradation, bandwidth reduction, queueing delay $\kappa_l$ spike, CPU/memory pressure, node/link failure ($a_n=0, a_l=0$), forecasted SLO degradation, or workload burst.
- **Anti-Thrashing & Hysteresis:** Suppress non-critical triggers when `stale_l=1`; require net chain latency gain $> \sum c_i^{\text{mig}} m_i + \Delta_{\text{hyst}}$ unless hard/SLO constraints fail.
- **Execution:** Identify affected workflows $\rightarrow$ generate candidate $\rightarrow$ validate migration headroom ($A_v \ge d_i$, $B_l^{\text{existing}} + b_i^{\text{mig}} \le B_l^{\text{cap}}$) & complete-chain SLOs $\rightarrow$ bounded repair if needed $\rightarrow$ make-before-break stateless migration $\rightarrow$ rollback to $x^{\text{prev}}$ on readiness failure.
