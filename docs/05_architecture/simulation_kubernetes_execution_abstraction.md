# Simulation and Kubernetes Execution Abstraction (Phase 4.4)

- **Common Execution Interface:** Both `SimPy` and the future `Kubernetes` adapter implement 7 conceptual operations: `read_infrastructure_state()`, `read_pod_placements()`, `get_network_telemetry()`, `apply_placement_decision()`, `check_placement_status()`, `execute_migration()`, and `collect_metrics()`.
- **Backend Consistency:** Core scheduling logic (`XGBoost`, `MAPPO`, `OR-Tools`) consumes only shared data contracts (`detailed_data_contracts.md`) and never depends on simulation-only internals. Unsupported real-cluster operations (e.g., exact instantaneous link-queue inspection) return explicit capability flags.
