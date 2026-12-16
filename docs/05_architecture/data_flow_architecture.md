# End-to-End Data Flow Architecture (Phase 4.1)

**Phase:** Phase 4.1 — Data Flow Design

---

## 1. 16-Step End-to-End Data Flow

1. **Application DAG Initialization:** DAG Manager loads E-commerce `ApplicationDAGSpec`, validates acyclicity, and builds `NetworkX` graph.
2. **Workflow & Workload Generation:** Chain Generator extracts ordered chains; Workload Generator emits request arrivals $\lambda(t)$ and workflow mix $p_w(t)$.
3. **Infrastructure & Network State Initialization:** Infrastructure Manager initializes heterogeneous edge worker nodes $N$ and network links $H=(N,L)$.
4. **Telemetry & System-State Updates:** Telemetry Aggregator ingests node/pod/link metrics and OpenTelemetry-aligned trace latencies, flagging stale links.
5. **XGBoost Network Forecasting:** Predictor forecasts short-horizon $(\hat{d}_l, \hat{B}_l^{\text{avail}})$ or applies conservative fallback if stale.
6. **Scheduling-State Preparation:** State Aggregator assembles `SchedulerObservation` and node-level action masks.
7. **Candidate Placement Generation:** Scheduler (`MAPPO` or baseline) proposes `CandidatePlacement` $x_{i,n}(t)$.
8. **Action Masking:** Invalid/unavailable/saturated nodes are masked prior to action selection.
9. **OR-Tools Validation & Bounded Repair:** Feasibility Engine validates Priority 1 & 2 constraints; if violated, attempts bounded repair.
10. **Complete-Chain SLO Feasibility Evaluation:** Evaluates $L_{C_w}(t) + \delta_w \le D_w^{\text{SLO}}$ across all active and incoming chains.
11. **Admission or Rejection:** If feasible, emits `ADMITTED`; if infeasible after repair, emits `REJECTED` with reason and **preserves existing running placements**.
12. **Migration Planning (If Required):** Migration Manager checks net-benefit + hysteresis $\Delta_{\text{hyst}}$ and temporary headroom before emitting `MigrationPlan`.
13. **Placement Application:** Orchestration Manager updates pod-to-node bindings and link bandwidth allocations.
14. **Simulation / Kubernetes Execution:** `SimPy` advances discrete events (or future K8s adapter binds pods).
15. **Metrics Collection:** Evaluation Engine records all 16 metrics (`metric_dictionary.md`) and archives run provenance.
16. **Dashboard Updates:** Presentation Layer renders topology, DAG, chains, forecasts vs. actuals, and SLO metrics.
