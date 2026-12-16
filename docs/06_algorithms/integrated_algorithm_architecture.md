# Integrated Algorithm Architecture (Phase 5.6)

**Phase:** Phase 5.6 — Integrated Algorithm Execution Architecture  
**Status:** `DRAFT — AWAITING HUMAN REVIEW`

## 1. 16-Step Integrated Execution Pipeline

| Step | Stage | Input | Output | Responsibility |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Collect Telemetry | `SimPy` / `Prometheus` & `OTel` | Raw `NetworkTelemetryRecord` | Telemetry Aggregator |
| 2 | Validate Freshness | Raw telemetry | Normalized metrics + `stale_l` | Telemetry Aggregator |
| 3 | Network Forecasting | Normalized history | `NetworkForecast` (or fallback) | XGBoost Predictor |
| 4 | Construct State | Infra snapshot + Forecast | `SchedulerObservation` + `ActionMask` | State Aggregator |
| 5 | Receive Trigger | Arrival or rescheduling event | Trigger context | Workload / Monitor |
| 6 | Derive Requirements | DAG + Trigger | Affected workflows $W$, chains $C_w$ | DAG & Chain Mgr |
| 7 | Generate Candidate | `SchedulerObservation` | `CandidatePlacement` | Selected Scheduler |
| 8 | Apply Action Mask | `ActionMask` | Masked valid node choices | Scheduler / Masker |
| 9 | Validate Candidate | `CandidatePlacement` | `FeasibilityResult` | OR-Tools Validator |
| 10 | Bounded Repair | Infeasible candidate | Repaired candidate (or `REJECTED`) | OR-Tools CP-SAT |
| 11 | Revalidate Repaired | Repaired candidate | Verified `FeasibilityResult` | OR-Tools Validator |
| 12 | SLO Admission Check | Validated placement | `ADMITTED` / `REJECTED` | Feasibility Engine |
| 13 | Migration Feasibility | `ADMITTED` + $x^{\text{prev}}$ | `MigrationPlan` (headroom + $\Delta_{\text{hyst}}$) | Migration Manager |
| 14 | Prepare Transaction | `PlacementDecision` / `MigrationPlan` | Reserved resources | Orchestrator |
| 15 | Commit Placement | Verified readiness | Updated state (or Rollback) | Orchestrator |
| 16 | Observe & Feedback | Execution outcomes | 16 metrics + RL reward/feedback | Eval Engine / MAPPO |
