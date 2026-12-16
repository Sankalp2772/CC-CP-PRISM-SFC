# PRISM-SFC Architecture Layers (Phase 4.1)

**Phase:** Phase 4.1 — Overall Software Architecture

---

## 1. Nine Logical Layers

| Layer | Key Subcomponents | Primary Role |
| :--- | :--- | :--- |
| **A. Application & Workload** | E-commerce application model, DAG manager (`NetworkX`), microservice-chain generator, workflow/request generator, workload profile manager | Represents the 9-microservice DAG, derives ordered chains, and generates arrival/burst workloads. |
| **B. Infrastructure & Network** | Kubernetes cluster abstraction, edge worker-node manager, pod placement state, CPU/memory resource manager, network topology manager, link bandwidth/latency model | Tracks heterogeneous edge nodes, pod bindings, and dynamic link capacities/latencies. |
| **C. Monitoring & State** | Prometheus metrics integration, OpenTelemetry traces, telemetry ingestion, system-state aggregation, historical metrics storage, current & predicted network-state manager | Collects, normalizes, and stores node, pod, link, and chain-latency telemetry; flags stale data. |
| **D. Prediction** | XGBoost prediction service, network latency forecaster, available-bandwidth forecaster, prediction metadata & freshness handler | Forecasts short-horizon inter-node latency and bandwidth with stale-telemetry fallback. |
| **E. Intelligent Scheduling** | Scheduling interface, MAPPO policy interface, candidate placement generator, heuristic baseline interface, centralized RL comparison interface | Proposes candidate complete-chain pod placements (agent decomposition deferred to Phase 4.2+). |
| **F. Feasibility & Optimization** | Action masking interface, OR-Tools constraint validator, bounded repair mechanism, hard constraint checker, complete-chain SLO evaluator, safe admission/rejection | Enforces Priority 1 & 2 hard constraints via hybrid masking + OR-Tools validation/repair. |
| **G. Orchestration & Migration** | Placement decision manager, migration planner, migration feasibility checker, placement state updater, rescheduling trigger manager, rollback/fallback handler | Executes admitted placements and net-beneficial stateless migrations; preserves running state on failure. |
| **H. Simulation & Evaluation** | SimPy simulation engine, Gymnasium environment interface, experiment config, baseline execution, metrics collection, statistical evaluation | Runs deterministic, seeded experiments and computes all 16 metrics (`metric_dictionary.md`). |
| **I. Presentation** | Dashboard architecture, cluster/DAG/chain/placement visualization, predicted vs. actual network plots, SLO & metrics views | Observes and controls experiments without replacing the scheduling engine. |
