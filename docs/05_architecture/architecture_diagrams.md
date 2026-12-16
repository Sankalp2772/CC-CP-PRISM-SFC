# PRISM-SFC Architecture Diagrams (Phase 4.1)

**Phase:** Phase 4.1 — Consolidated Mermaid Diagrams

---

## 1. Overall PRISM-SFC Architecture
*(See [overall_architecture.md](file:///d:/CC%20Course%20Project/PRISM-SFC/docs/05_architecture/overall_architecture.md) for full layered diagram.)*

## 2. Component Interaction Diagram
*(See [component_interaction.md](file:///d:/CC%20Course%20Project/PRISM-SFC/docs/05_architecture/component_interaction.md) for sequence diagram.)*

## 3. End-to-End Scheduling Control Flow

```mermaid
flowchart TD
    A["Request / Trigger"] --> B["Collect & Normalize Telemetry"]
    B --> C["XGBoost Network Forecast (or Fallback)"]
    C --> D["Prepare Observation + Action Mask"]
    D --> E["MAPPO / Baseline Candidate Placement"]
    E --> F{"OR-Tools Hard & SLO Check"}
    F -- Feasible --> G["Admit & Apply Placement / Migration"]
    F -- Infeasible --> H["OR-Tools Bounded Repair"]
    H -- Repaired --> G
    H -- Unrepairable --> I["Safe Rejection (Preserve Running State)"]
```

## 4. Simulation Execution Architecture

```mermaid
flowchart LR
    Cfg["Experiment Config + Seed"] --> Sim["SimPy Discrete-Event Engine"]
    Sim <--> Gym["Gymnasium Env Wrapper"]
    Gym <--> Core["PRISM-SFC Core (XGBoost + MAPPO + OR-Tools)"]
    Sim --> Eval["16-Metric Evaluator & Archive"]
```

## 5. Future Kubernetes Integration Architecture

```mermaid
flowchart LR
    Core["PRISM-SFC Core"] --> Adapter["Kubernetes Cluster Adapter"]
    Adapter -->|Pod Bindings| API["kube-apiserver (Single Cluster)"]
    API --> Nodes["Heterogeneous Edge Worker Nodes"]
    Nodes --> Prom["Prometheus (Node/Pod/Link)"]
    Nodes --> OTel["OpenTelemetry (Chain Traces)"]
    Prom --> Core
    OTel --> Core
```

## 6. Data and Telemetry Flow

```mermaid
flowchart LR
    Nodes["Edge Nodes & Links"] -->|Raw Metrics| Prom["Telemetry Aggregator"]
    Prom -->|Normalized History| XGB["XGBoost Predictor"]
    XGB -->|Forecasts| Obs["Scheduler Observation"]
    Prom -->|Current State| Obs
    Obs --> Sched["Scheduler"]
```
