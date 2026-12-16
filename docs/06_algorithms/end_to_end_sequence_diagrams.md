# End-to-End Sequence Diagrams (Phase 5.6)

## 1. Initial Deployment & Infeasible Rejection
```mermaid
sequenceDiagram
    participant App as Workload/DAG
    participant Pred as XGBoost
    participant Sch as Scheduler
    participant ORT as OR-Tools
    participant Tx as Orchestrator
    App->>Pred: Telemetry History
    Pred-->>Sch: NetworkForecast + Obs + Mask
    Sch->>ORT: CandidatePlacement
    alt Feasible or Repaired
        ORT-->>Tx: ADMITTED
        Tx->>Tx: Prepare -> Reserve -> Ready -> Commit
    else Infeasible / Timeout
        ORT-->>Tx: REJECTED (Preserve State)
    end
```

## 2. Dynamic Rescheduling, Migration Failure & Node Failure
```mermaid
sequenceDiagram
    participant Mon as Monitor
    participant Sch as Scheduler
    participant ORT as OR-Tools
    participant Tx as Orchestrator
    participant Sim as SimPy / K8s
    Mon->>Sch: Trigger (Congestion / Node Failure)
    Sch->>ORT: CandidatePlacement
    ORT-->>Tx: ADMITTED + MigrationPlan
    Tx->>Sim: Make-Before-Break Deploy
    alt Target Ready & Version Current
        Sim-->>Tx: Ready
        Tx->>Sim: Commit & Release Old Pods
    else Readiness Fail or Node Fail
        Sim-->>Tx: Failure
        Tx->>Sim: Rollback (Preserve x_prev)
    end
```
