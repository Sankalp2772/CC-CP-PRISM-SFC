# Mathematical Model Validation and Consistency Audit

**Phase:** Phase 3.2–3.5 — Mathematical Model Validation

---

## 1. Dimensional Consistency Check
- **Latency Equations:** All terms in $L_{C_w}(t)$ ($t_i^{\text{base}}/\mu_n$, $q_i(t)$, $d_l^{\text{base}}$, $d_l^{\text{queue}}$, $s_{i,j}/\tilde{B}_l^{\text{avail}}$) resolve consistently to milliseconds (`ms`).
- **Bandwidth Equations:** $\lambda_{i,j}(t)$ (`req/s`) $\times s_{i,j}$ (`Mb/req`) $= b_{i,j}(t)$ (`Mbps`), matching $\tilde{B}_l^{\text{avail}}(t)$ (`Mbps`).
- **Resource Equations:** $d_i^{\text{cpu}}$ (`vCPU`) and $d_i^{\text{mem}}$ (`MB`) match $C_n^{\text{cpu}}$ and $C_n^{\text{mem}}$.

## 2. Inconsistencies Discovered & Clarified from Phase 3.1
1. **Routing Assumption:** Phase 3.1 left inter-node path selection implicit; Phase 3.3 explicitly fixes shortest-path routing $P(u,v)$ on $H=(N,L)$ to avoid unmodeled routing variables.
2. **P95 Latency:** Clarified that Application P95 latency is computed from the empirical request-level latency distribution, not by summing average stage latencies.
3. **Shared Edge Workload:** Formalized $\lambda_{i,j}(t) = \lambda(t)\sum_w p_w(t)\pi_{i,j}^w$ so shared microservices/edges are never double-counted.

## 3. Remaining Open Decisions (Deferred to Phase 4 / Algorithm Design)
- MAPPO agent decomposition and comparison against alternative schedulers.
- Action masking vs. OR-Tools repair vs. hybrid feasibility enforcement.
- XGBoost prediction horizon, feature window, and staleness threshold.
- Numerical Priority 3 objective weights and hysteresis threshold $\Delta_{\text{hyst}}$.
