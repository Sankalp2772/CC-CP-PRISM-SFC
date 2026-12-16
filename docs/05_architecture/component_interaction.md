# Component Interaction Architecture (Phase 4.1)

**Phase:** Phase 4.1 — Component Design

---

## 1. Interaction Overview

```mermaid
sequenceDiagram
    participant Sim as SimPy / K8s Adapter
    participant Mon as Telemetry & State Aggregator
    participant Pred as XGBoost Predictor
    participant Sched as Scheduler (MAPPO / Baseline)
    participant Feas as OR-Tools Feasibility & Repair
    participant Orch as Orchestration & Migration Mgr
    participant Dash as Dashboard

    Sim->>Mon: Raw Telemetry & Request Events
    Mon->>Pred: Normalized Telemetry History
    Pred-->>Mon: NetworkForecast (or fallback)
    Mon->>Sched: SchedulerObservation + Action Mask
    Sched->>Feas: CandidatePlacement
    alt Feasible
        Feas-->>Orch: FeasibilityResult (ADMITTED)
        Orch->>Sim: Placement / MigrationPlan
    else Infeasible
        Feas->>Feas: Bounded Repair Attempt
        alt Repaired
            Feas-->>Orch: FeasibilityResult (REPAIRED & ADMITTED)
            Orch->>Sim: Repaired Placement
        else Still Infeasible
            Feas-->>Orch: FeasibilityResult (REJECTED + Reason)
            Orch->>Sim: Safe Rejection (Preserve Existing State)
        end
    end
    Sim->>Dash: ExperimentMetrics & State Snapshots
```
