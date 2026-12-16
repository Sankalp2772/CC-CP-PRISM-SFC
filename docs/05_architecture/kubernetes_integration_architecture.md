# Future Kubernetes Integration Architecture (Phase 4.1)

**Phase:** Phase 4.1 — Practical Kubernetes Adapter Design  
**Scope:** Single Kubernetes cluster (`ADR-0005`), standard pod & Service networking (`ADR-0002`).  
**Disclaimer:** This is a future architectural blueprint; no manifests or live clusters are configured, and simulation does **not** automatically reproduce real Kubernetes network performance.

---

## 1. Adapter Separation

The PRISM-SFC core (`XGBoost` + `MAPPO`/Scheduler + `OR-Tools` + `Orchestration Manager`) interacts with execution backends through an abstract **Cluster Execution Interface**, allowing `SimPy` to be swapped for a **Kubernetes Adapter** in Phase 7:

- **Kubernetes API (`kube-apiserver`):** Reads `Node` capacities/allocatable resources and `Pod` statuses; applies placement decisions via custom scheduler binding or pod `nodeName`/scheduler-extender.
- **Kubernetes Services:** Standard `ClusterIP` Services handle pod-to-pod microservice routing (no `NSM` required).
- **Prometheus:** Scrapes `kubelet`, `cAdvisor`, and node-exporter metrics for CPU, memory, and network telemetry.
- **OpenTelemetry:** Collects distributed tracing spans across the 9 E-commerce microservices to measure empirical chain and P95 latencies.
