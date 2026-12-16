# Component Dependency Matrix (Phase 4.2)

**Rule:** No circular dependencies. Components must interact via explicit data contracts—never mutating another component's internal state directly.

| Component | Depends On | Independent Of | Forbidden Direct Access |
| :--- | :--- | :--- | :--- |
| **DAG & Chain Mgr** | `NetworkX` | `SimPy`, `XGBoost`, `PyTorch`, `OR-Tools` | Infra/Pod registries |
| **Workload Generator** | `SimPy` clock, DAG/Workflow specs | `XGBoost`, `MAPPO`, `OR-Tools` | Placement state |
| **Infra & Network Mgr** | `NetworkX` | `XGBoost`, `MAPPO`, `SimPy` internals | Predictor/Scheduler internals |
| **Telemetry & State Aggregator** | Infra Mgr (snapshots) | `MAPPO`, `OR-Tools` | Mutating Infra/Placement state |
| **XGBoost Predictor** | Telemetry Aggregator | `MAPPO`, `OR-Tools`, `SimPy` | Infra/Placement state |
| **Scheduler (MAPPO / Baselines)** | State Aggregator (Obs + Mask) | `SimPy` internals, `OR-Tools` internals | Mutating Infra/Placement state |
| **Feasibility & Repair (`OR-Tools`)** | Infra snapshots, Forecast, Candidate | `MAPPO` policy weights, `SimPy` | Mutating Infra/Placement state |
| **Migration Manager** | Feasibility Engine, Infra snapshots | `XGBoost` internals, `MAPPO` weights | Bypassing Feasibility Engine |
| **SimPy & Eval Engine** | All core via `Gymnasium` / Orchestrator | Future `Kubernetes` Adapter | — |
| **Dashboard** | Eval Engine (read-only metrics/state) | Core scheduling loop | Replacing/bypassing Scheduler |
