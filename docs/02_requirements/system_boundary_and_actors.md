# PRISM-SFC System Boundary and External Actors (Revised)

**Phase:** Phase 2 — System Requirements Engineering  
**Scope:** Simulation-first orchestration of **application microservice chains** across **heterogeneous Kubernetes edge worker nodes** (`ADR-0003`, `ADR-0004`, `ADR-0005`).

---

## 1. System Boundary

The **PRISM-SFC System** encompasses DAG/microservice-chain formation, short-horizon network condition prediction, complete-chain placement optimization, feasibility validation, migration-aware rescheduling, and experiment/monitoring coordination. In the simulation-first realization, Kubernetes edge worker nodes, inter-node network links, and pod execution are simulated in `SimPy`, aligned with `Kubernetes`, `Prometheus`, and `OpenTelemetry` abstractions.

```mermaid
flowchart LR
    Owner["Application Owner / Workload Submitter"] -->|E-commerce DAG + Chain SLOs| Ctrl["PRISM-SFC Orchestration Controller"]
    TelSrc["Network Telemetry Source"] -->|Inter-Node RTT, BW, Congestion| Ctrl
    Mon["Monitoring & Metrics System"] -->|Pod/Node/Chain Metrics & SLO Feedback| Ctrl
    Ctrl -->|Pod Placement & Migration Plan| K8sCP["Kubernetes Control Plane / Edge Scheduler"]
    K8sCP -->|Binds Pods| Nodes["Edge Worker Nodes"]
    Nodes -->|Hosts| Pods["Application Microservice Pods"]
    Pods <-->|Chain Traffic Across Links| Net["Inter-Node Network Topology"]
    Net -->|Telemetry| TelSrc
```

---

## 2. Actors and Responsibilities

| Actor | Type | Primary Responsibilities |
| :--- | :--- | :--- |
| **Application Owner / Workload Submitter** | External | Submits E-commerce + Digital Payment DAG workloads, microservice-chain SLOs, and deadlines; receives admission/rejection feedback. |
| **PRISM-SFC Orchestration Controller** | System Core | Validates DAGs, forms ordered microservice chains, predicts inter-node network conditions, computes complete-chain pod placements, checks feasibility, and manages migration-aware rescheduling. |
| **Kubernetes Control Plane / Edge Scheduler** | External (Simulated / Target K8s) | Binds microservice pods to assigned edge worker nodes and executes pod migrations. |
| **Edge Worker Nodes** | External (Simulated / Target K8s) | Heterogeneous compute nodes with finite CPU and memory capacities hosting application microservice pods. |
| **Network Telemetry Source** | External (Simulated / Target Probes) | Supplies inter-node link RTT, available bandwidth, packet loss, and congestion indicators. |
| **Monitoring and Metrics System** | External (Simulated / Target Prometheus/OTel) | Records end-to-end chain latency, application P95 latency, SLO violations, utilization, and migration metrics. |
| **Application Microservice Pods** | Workload Entity | Containerized microservices (e.g., `Order Management`, `Inventory`, `Payment Processing`) communicating along ordered chains. |
