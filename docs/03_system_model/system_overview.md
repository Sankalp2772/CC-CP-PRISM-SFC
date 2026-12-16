# PRISM-SFC System Overview

**Phase:** Phase 3.1 — System Model Definition  
**Status:** `DRAFT — AWAITING HUMAN REVIEW`  
**Baseline:** Single Kubernetes cluster with heterogeneous edge worker nodes (`ADR-0005`), E-commerce + Digital Payment Ecosystem, ordered application microservice chains (`ADR-0004`), simulation-first validation (`ADR-0003`).

---

## 1. Layered System Architecture

PRISM-SFC models a ten-layer coupled system:

```mermaid
flowchart TB
    W["6. Workload & Request Model"] -->|Arrivals & Workflow Mix| A["1. Application & Microservice Layer"]
    A -->|Dependencies| D["2. Microservice DAG & Chain Abstraction"]
    D -->|Pod Specs & Chain SLOs| O["8. Prediction & Scheduling Control Loop"]
    M["7. Monitoring & Telemetry Layer (Prometheus / OTel)"] -->|Metrics & Forecasts| O
    O -->|Placement & Migration Plan| K["3. Kubernetes Orchestration Layer"]
    O -->|Rescheduling Decisions| Mig["10. Migration & Rescheduling Model"]
    K -->|Schedules Pods| E["4. Edge Infrastructure Layer (Worker Nodes)"]
    E -->|Inter-Node Links| N["5. Network Topology & Communication Layer"]
    N -->|Link Delays & Congestion| S["9. SLO & Performance Model"]
    E -->|Compute & Queueing| S
    S -->|SLO Feedback| M
```

### Layer Interactions
1. **Application & Microservice Layer:** Defines the 9 E-commerce + Digital Payment microservices, their responsibilities, sync/async communication, and resource demands.
2. **Microservice DAG & Chain Abstraction:** Represents the application as a DAG (`NetworkX`) and extracts ordered **microservice chains (SFCs)** corresponding to user workflows.
3. **Kubernetes Orchestration Layer:** Maps microservices to Kubernetes pods and binds pods to eligible edge worker nodes via the control plane.
4. **Edge Infrastructure Layer:** Models heterogeneous edge worker nodes with finite CPU, memory, and processing characteristics.
5. **Network Topology & Communication Layer:** Models intra-node vs. inter-node communication, link latency, bandwidth capacity, utilization, and dynamic congestion.
6. **Workload & Request Model:** Models incoming request rates, workflow selection probabilities, concurrent requests, and bursts.
7. **Monitoring & Telemetry Layer:** Collects node, pod, network, and chain-latency telemetry (`Prometheus` / `OpenTelemetry` aligned) to feed short-horizon forecasting (`XGBoost`, proposed).
8. **Prediction & Scheduling Control Loop:** Integrates telemetry and forecasts to generate, validate (`OR-Tools`, proposed), and apply complete-chain placements (`MAPPO`, proposed if justified).
9. **SLO & Performance Model:** Evaluates end-to-end chain latency, P95 latency, and SLO compliance across complete workflows.
10. **Migration & Rescheduling Model:** Evaluates net-beneficial stateless pod migrations under network or resource shifts while preserving placement stability.
