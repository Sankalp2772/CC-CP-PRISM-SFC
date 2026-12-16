# P95 Latency and SLO Feasibility Validation (Phase 3.6–3.7)

**Phase:** Phase 3.6–3.7 — Latency & SLO Validation

---

## 1. Latency Component Distinctions

1. **Mean Processing Latency:** $t_i^{\text{base}} / \mu_n$ (`ms`) on assigned node $n$.
2. **Queueing Latency:** $q_i(t)$ at pod $i$ and $d_l^{\text{queue}}(t)$ on link $l$, increasing with utilization.
3. **Network Communication Latency:** $d_{i,j}^{\text{comm}}(u, v, t)$ (`0` if co-located $u=v$; propagation + queueing + transmission if $u \neq v$).
4. **Request-Level End-to-End Latency ($L_{\text{DAG}}(r)$):** Realized critical-path latency of a single request $r$, using $\max$ at parallel synchronization points and excluding asynchronous off-critical-path services (e.g., `Notification`).
5. **Empirical P95 Latency ($L_{\text{app}}^{P95}$):** 95th percentile of $\{L_{\text{DAG}}(r)\}_{r \in R_{\text{adm}}}$ measured **post-execution** in simulation.

---

## 2. Scheduling-Time SLO Feasibility vs. Post-Execution P95

Because the scheduler cannot observe future empirical P95 of unexecuted requests, scheduling-time SLO feasibility uses **analytical/conservative latency estimation**:

| Approach | Role in PRISM-SFC | Guarantee Level |
| :--- | :--- | :--- |
| **Analytical Estimation** | Evaluates $L_{C_w}(t)$ using current/forecasted $(\tilde{d}_l, \tilde{B}_l^{\text{avail}})$ and queueing estimates. | Necessary baseline check. |
| **Conservative Bounds** | Adds a configurable uncertainty/safety margin $\delta_w \ge 0$ ($L_{C_w}(t) + \delta_w \le D_w^{\text{SLO}}$) to hedge against forecast error and tail variance. | **Recommended** for scheduling-time gate; does **not** mathematically guarantee 100% empirical P95 compliance under unbounded bursts, which is verified post-execution in `SimPy`. |
| **Historical Percentile** | Feeds recent observed P95/mean gap back into $\delta_w$ adaptation. | Adaptive calibration. |
