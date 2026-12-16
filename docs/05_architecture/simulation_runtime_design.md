# SimPy Simulation Runtime Design (Phase 4.4)

**Phase:** Phase 4.4 — Simulation Execution Design (`ADR-0003`)

---

## 1. Simulation Lifecycle & Event-Driven Clock
- **Lifecycle:** `Initialize (load config, seed, DAG, topology)` $\rightarrow$ `Warm-up Period` $\rightarrow$ `Measurement Period` $\rightarrow$ `Teardown & Archive (16 metrics)`.
- **Clock & Event Ordering:** `SimPy` advances discrete simulation time `env.now` (`seconds`/`ms`) strictly on scheduled events—avoiding unnecessary polling:
  1. **Workload Arrival Events:** Triggered by inter-arrival generator $\lambda(t)$.
  2. **Microservice Execution, Queueing & Completion Events:** Triggered per pod invocation; completion triggers downstream DAG edges.
  3. **Network Communication Events:** Triggered on inter-node edge traversal ($u \neq v$).
  4. **Telemetry & Prediction Events:** Periodic interval triggers `Telemetry Aggregator` $\rightarrow$ `XGBoost Predictor`.
  5. **Scheduling & Migration Events:** Triggered by new arrivals, periodic rescheduling intervals, or node/link failure events.
  6. **SLO Evaluation Events:** Triggered on request completion to record $L_{\text{DAG}}(r)$ and chain latencies.
