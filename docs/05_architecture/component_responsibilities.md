# Component Responsibilities (Phase 4.1)

**Phase:** Phase 4.1 — Component Design

---

| Component | Layer | Purpose & Responsibilities | Inputs | Outputs | Deps | FRs | Math Model | Env |
| :--- | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **DAG & Chain Manager** | A | Ingests E-commerce DAG, validates acyclicity, extracts ordered chains. | `ApplicationDAGSpec` | Validated DAG, `MicroserviceChain` list | `NetworkX` | `FR-01`, `FR-02` | $G=(V,E), C_w$ | Both |
| **Workload Generator** | A | Generates request arrivals, workflow mix $p_w$, and bursts. | Workload config, seed | Request arrival events | `SimPy` | `FR-14` | $\lambda(t), \lambda_{i,j}(t)$ | Sim |
| **Infrastructure & Network Manager** | B | Tracks edge nodes, CPU/mem, pod bindings, and link topology $H=(N,L)$. | `EdgeInfrastructureSpec`, placement updates | `InfrastructureState` | `NetworkX` | `FR-03`, `FR-07` | $N, L, P(u,v)$ | Both |
| **Telemetry & State Aggregator** | C | Ingests/normalizes Prometheus/OTel metrics; flags stale telemetry. | Raw `TelemetryRecord` | Normalized state, `stale_l(t)` | — | `FR-04`, `FR-13` | $\text{stale}_l(t)$ | Both |
| **XGBoost Predictor** | D | Forecasts short-horizon link latency & available bandwidth; handles fallback. | Normalized telemetry history | `NetworkForecast` | `XGBoost` | `FR-05` | $\hat{d}_l, \hat{B}_l^{\text{avail}}$ | Both |
| **Scheduler (MAPPO / Baselines)** | E | Generates candidate complete-chain pod placements using masked observations. | `SchedulerObservation`, action mask | `CandidatePlacement` | `PyTorch`, `Gymnasium` | `FR-06`, `FR-10` | $x_{i,n}(t)$ | Both |
| **Feasibility & Repair Engine** | F | Validates hard constraints & chain SLOs; performs bounded repair or safe rejection. | `CandidatePlacement`, `InfrastructureState`, `NetworkForecast` | `FeasibilityResult` (`ADMITTED`/`REJECTED`) | `OR-Tools` | `FR-07`, `FR-08`, `FR-09` | Priority 1 & 2 constraints | Both |
| **Orchestration & Migration Manager** | G | Evaluates migration net-benefit/hysteresis, applies plans, handles rollback. | `FeasibilityResult`, `PlacementDecision` | `MigrationPlan`, updated state | — | `FR-11`, `FR-12` | $m_i(t), \Delta_{\text{hyst}}$ | Both |
| **SimPy & Evaluation Engine** | H | Executes discrete-event simulation, logs 16 metrics, archives runs. | Experiment config, seeds | `ExperimentMetrics`, run archive | `SimPy`, `Gymnasium` | `FR-13`, `FR-14` | All 16 metrics | Sim |
| **Experiment Dashboard** | I | Visualizes topology, DAG, chains, forecasts vs. actuals, and SLOs. | `ExperimentMetrics`, state snapshots | UI views, experiment triggers | `FastAPI`, `React` | — | — | Both |
