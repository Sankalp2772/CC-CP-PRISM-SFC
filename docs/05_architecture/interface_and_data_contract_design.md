# Interface and Data Contract Design (Phase 4.1)

**Phase:** Phase 4.1 — Component Communication Contracts  
**Note:** Conceptual contracts only; no Python schemas or API code implemented yet.

---

| Interface Name | Producer | Consumer | Input Data | Output Data | Trigger | Error / Failure Handling |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Application DAG** | Submitter / Config | DAG Manager | `ApplicationDAGSpec` | Validated `NetworkX` DAG | App submission | Reject cyclic/incomplete DAG with error. |
| **Microservice Chain** | DAG Manager | Scheduler, Feasibility | Validated DAG | Ordered `MicroserviceChain` list | DAG validation | Reject disconnected/invalid chains. |
| **Infrastructure State** | Infra Manager | Aggregator, Feasibility | Node/link updates | `InfrastructureState` snapshot | Init / placement / failure | Exclude down nodes/links ($a_n=0, a_l=0$). |
| **Network Telemetry** | SimPy / Prometheus | Telemetry Aggregator | Raw `TelemetryRecord` | Normalized metrics + `stale_l` | Periodic interval | Flag `stale_l=1` on timeout/NaN. |
| **Network Forecast** | XGBoost Predictor | Aggregator, Scheduler | Normalized history | `NetworkForecast` $(\tilde{d}_l, \tilde{B}_l^{\text{avail}})$ | Telemetry update | Conservative fallback if stale/unavailable. |
| **Scheduler Observation** | State Aggregator | Scheduler (MAPPO/Baseline) | State + Forecast + Mask | `SchedulerObservation` | Scheduling step | Abort step safely if state invalid. |
| **Candidate Placement** | Scheduler | Feasibility Engine | `SchedulerObservation` | `CandidatePlacement` $x_{i,n}(t)$ | Policy inference | Fallback to baseline/no-op if malformed. |
| **Feasibility Result** | OR-Tools Engine | Orchestration Manager | `CandidatePlacement` + State | `FeasibilityResult` (`ADMITTED`/`REJECTED`) | Candidate received | Bounded repair; if still infeasible, `REJECTED`. |
| **Placement Decision** | Orchestration Manager | SimPy / K8s Adapter | `FeasibilityResult` | `PlacementDecision` | `ADMITTED` | Rollback/preserve existing state on failure. |
| **Migration Request** | Migration Planner | Feasibility, SimPy/K8s | SLO alert / forecast | `MigrationPlan` | Rescheduling trigger | Abort migration ($m_i=0$) if headroom insufficient. |
| **Experiment Metrics** | Evaluation Engine | Dashboard, Archive | Runtime events | `ExperimentMetrics` (16 metrics) | Window / run end | Log warning on metric gap; never fabricate. |
