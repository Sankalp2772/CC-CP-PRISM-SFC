# PRISM-SFC Overall Software Architecture (Phase 4.1)

**Phase:** Phase 4.1 — Overall Software Architecture and Component Design  
**Status:** `DRAFT — AWAITING HUMAN REVIEW`  
**Baseline:** Single Kubernetes cluster with heterogeneous edge worker nodes (`ADR-0005`), E-commerce + Digital Payment Ecosystem, ordered application microservice chains (`ADR-0004`), simulation-first validation (`ADR-0003`), hybrid feasibility enforcement (`Phase 3.6`).

---

## 1. Architectural Principles

1. **Simulation-First, Adapter-Ready:** Core orchestration, prediction, scheduling, and feasibility validation operate identically against a `SimPy` + `Gymnasium` simulation backend or a future `Kubernetes` cluster adapter.
2. **Strict Separation of Concerns:** Application/workload modeling, infrastructure/network state, telemetry, `XGBoost` forecasting, `MAPPO`/baseline scheduling, `OR-Tools` feasibility/repair, migration orchestration, and dashboard presentation are decoupled via explicit data contracts.
3. **Safety & Feasibility Gate:** No placement or migration is applied without passing `OR-Tools` hard-constraint and complete-chain SLO feasibility validation.
4. **Stateless Migration:** Initial architecture supports stateless-migratable pods only (`ASM-01`).

---

## 2. High-Level Architecture Diagram

```mermaid
flowchart TB
    subgraph Pres["I. Presentation Layer (Observer/Control)"]
        Dash["Dashboard (React + FastAPI, proposed)"]
    end
    subgraph SimEval["H. Simulation & Evaluation Layer"]
        SimPy["SimPy Engine"] --> Gym["Gymnasium Env"]
        Eval["Metrics & Statistical Evaluator"]
    end
    subgraph Core["Core PRISM-SFC Orchestration"]
        App["A. Application & Workload Layer"] --> Sched["E. Intelligent Scheduling Layer (MAPPO / Baselines)"]
        Infra["B. Infrastructure & Network Layer"] --> Mon["C. Monitoring & State Layer"]
        Mon --> Pred["D. Prediction Layer (XGBoost)"]
        Pred --> Sched
        Sched --> Feas["F. Feasibility & Optimization Layer (OR-Tools)"]
        Feas --> Orch["G. Orchestration & Migration Layer"]
    end
    Orch --> SimPy
    Orch -.->|Future Adapter| K8s["Kubernetes Cluster (Pod/Service API)"]
    SimPy --> Mon
    Eval --> Dash
```
