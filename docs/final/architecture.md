# PRISM-SFC — Final System Architecture

## 1. Layered Architecture
- **Application & Workload (`src/application_model/`):** 9-microservice E-commerce + Digital Payment DAG, 3 synchronous workflows + detached async `notification`.
- **Infrastructure & Simulation (`src/infrastructure/`, `simulation/`):** `ClusterManager` (5 heterogeneous edge nodes, 5 links) + SimPy discrete-event engine.
- **Forecasting (`src/forecasting/`):** Causal feature engineering, XGBoost + persistence selection.
- **Schedulers (`src/schedulers/`, `src/rl/`):** `B1`–`B5` heuristics, 9-agent `MAPPO`, `CentralizedPPO`.
- **Feasibility & Repair (`src/feasibility/`):** Deterministic `validate_global_feasibility()`, OR-Tools CP-SAT `bounded_repair_placement()`, `validate_migration_feasibility()`, `preserve_existing_or_reject()`.
- **Orchestration (`src/orchestration/`):** `IntegratedOrchestrator`, `ReschedulingController`, `TransactionalMigrationManager`.
- **Monitoring & K8s (`src/api/`, `frontend/`, `src/kubernetes_adapter/`):** FastAPI + WebSocket + React dashboard; opt-in `KubernetesAdapter`.
