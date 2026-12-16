# PRISM-SFC — Detailed System Architecture Diagram

```mermaid
flowchart TB
    subgraph APP["1. Application & Workload Layer (src/application_model/)"]
        DAG["E-Commerce + Digital Payment DAG<br/>(9 Microservices)"]
        WF["3 Synchronous Workflows:<br/>Browsing, Order, Payment"]
        ASYNC["Detached Async:<br/>notification (Excluded from Sync SLO)"]
        DAG --> WF
        DAG -. async .-> ASYNC
    end

    subgraph INFRA["2. Infrastructure & SimPy Simulation (src/infrastructure/, simulation/)"]
        CM["ClusterManager<br/>(Immutable Snapshots + PlacementVersion)"]
        NODES["5 Heterogeneous Edge Nodes<br/>(4-16 vCPU, 4-64 GiB, speed 0.8-1.8)"]
        LINKS["5 Capacitated Links<br/>(200-1000 Mbps, SimPy Queueing Delay)"]
        CM --> NODES
        CM --> LINKS
    end

    subgraph FC["3. Network Forecasting (src/forecasting/)"]
        FE["Causal Lag (3) & Rolling (5) Features"]
        XGB["Shared XGBoost Regressors<br/>(Latency ms & Avail BW Mbps)"]
        PERS["Persistence Baseline<br/>(Validation-Selected Fallback)"]
        FE --> XGB
        FE --> PERS
    end

    subgraph SCHED["4. Intelligent Schedulers (src/schedulers/, src/rl/)"]
        HEUR["B1-B5 Heuristics<br/>(FirstFit, BestFit, NetAware, ChainAware, Predictive)"]
        MAPPO["9-Agent CTDE MAPPO<br/>(SharedActor + CentralizedCritic)"]
        CPPO["Centralized PPO<br/>(9x5 Joint Policy + Value Head)"]
    end

    subgraph FEAS["5. Global Feasibility & CP-SAT Repair (src/feasibility/)"]
        VAL["validate_global_feasibility()<br/>Node CPU/Mem, B_existing+B_cand<=B_cap, Chain SLO"]
        CPSAT["OR-Tools CP-SAT Bounded Repair<br/>(Min Hamming Distance, 5-Status Handling)"]
        REVAL["Independent Revalidation & Safe Fallback"]
        VAL -->|Infeasible| CPSAT --> REVAL
    end

    subgraph ORCH["6. Integrated Orchestration (src/orchestration/)"]
        IO["IntegratedOrchestrator<br/>(initial_placement / reschedule)"]
        RC["ReschedulingController<br/>(Cooldown 10s + No-Op Suppression)"]
        TM["TransactionalMigrationManager<br/>(RLock, expected_version, Make-Before-Break, Rollback)"]
        IO --> RC
        IO --> TM
    end

    subgraph MON["7. Monitoring & Kubernetes Adapter (src/api/, frontend/, src/kubernetes_adapter/)"]
        API["FastAPI + WebSocket (/ws/telemetry, /api/*)"]
        UI["React TypeScript Dashboard (7 Views)"]
        K8S["KubernetesAdapter (Opt-In: PRISM_EXECUTION_MODE=kubernetes)<br/>Minimal nodeSelector Patch + Readiness + Rollback"]
        API <--> UI
    end

    APP --> IO
    INFRA --> FC
    INFRA --> SCHED
    FC --> SCHED
    SCHED --> VAL
    VAL -->|Feasible| TM
    REVAL -->|Repaired & Valid| TM
    TM -->|Atomic Commit| CM
    IO --> API
    IO -. opt-in .-> K8S
```
