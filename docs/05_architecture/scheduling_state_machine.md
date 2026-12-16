# Scheduling State Machine (Phase 4.3)

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> OBSERVING : Trigger / Arrival
    OBSERVING --> FORECASTING : Telemetry Normalized
    FORECASTING --> CANDIDATE_GENERATION : Forecast / Fallback Ready
    CANDIDATE_GENERATION --> MASKING : Apply Node Mask
    MASKING --> VALIDATING : Candidate Proposed
    MASKING --> ADMISSION_REJECTED : Empty Mask
    VALIDATING --> SLO_CHECK : Hard Constraints OK
    VALIDATING --> REPAIRING : Hard Constraint Violation
    SLO_CHECK --> ADMISSION_ACCEPTED : Chain SLOs OK
    SLO_CHECK --> REPAIRING : SLO Violation
    REPAIRING --> ADMISSION_ACCEPTED : Repaired & Feasible
    REPAIRING --> ADMISSION_REJECTED : Infeasible / Timeout
    ADMISSION_ACCEPTED --> COMMITTED : Initial Placement
    ADMISSION_ACCEPTED --> MIGRATION_PLANNING : Rescheduling Trigger
    MIGRATION_PLANNING --> MIGRATING : Headroom & Hysteresis OK
    MIGRATION_PLANNING --> COMMITTED : No-Op (Hysteresis)
    MIGRATING --> COMMITTED : Readiness OK
    MIGRATING --> ROLLBACK : Migration Failure
    ROLLBACK --> MONITORING : State Preserved
    COMMITTED --> MONITORING : State Updated
    ADMISSION_REJECTED --> MONITORING : Logged & Preserved
    MONITORING --> IDLE : Window Complete
```
