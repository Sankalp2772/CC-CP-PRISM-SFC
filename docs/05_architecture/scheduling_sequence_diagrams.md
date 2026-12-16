# Scheduling Sequence Diagrams (Phase 4.3)

## 1. Initial Placement & Normal Scheduling
```mermaid
sequenceDiagram
    participant WG as Workload Gen
    participant MON as Telemetry/State
    participant XGB as XGBoost
    participant SCH as Scheduler
    participant ORT as OR-Tools
    participant SIM as SimPy
    WG->>MON: Request Arrival
    MON->>XGB: Telemetry History
    XGB-->>MON: NetworkForecast
    MON->>SCH: SchedulerObservation + Mask
    SCH->>ORT: CandidatePlacement
    ORT-->>SIM: FeasibilityResult (ADMITTED)
```

## 2. Infeasible Candidate & Bounded Repair
```mermaid
sequenceDiagram
    participant SCH as Scheduler
    participant ORT as OR-Tools
    participant ORCH as Orchestrator
    SCH->>ORT: CandidatePlacement
    ORT->>ORT: Validate -> Infeasible
    ORT->>ORT: Bounded Repair
    alt Repaired
        ORT-->>ORCH: ADMITTED (Repaired)
    else Unrepairable / Timeout
        ORT-->>ORCH: REJECTED (Preserve State)
    end
```

## 3. Dynamic Rescheduling, Migration & Rollback
```mermaid
sequenceDiagram
    participant MON as Monitor
    participant MIG as Migration Mgr
    participant ORT as OR-Tools
    participant SIM as SimPy
    MON->>MIG: SLO Alert / Forecast Degradation
    MIG->>ORT: Verify Headroom & SLOs
    alt Approved & Hysteresis Met
        MIG->>SIM: Execute Make-Before-Break Migration
        alt Success
            SIM-->>MIG: MigrationResult (success=true)
        else Failure
            SIM-->>MIG: MigrationResult (rolled_back=true)
        end
    else Aborted
        MIG-->>MON: No-Op (Preserve Placement)
    end
```
