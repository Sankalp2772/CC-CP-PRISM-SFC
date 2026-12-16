# PRISM-SFC Project Charter

**Project Name:** PRISM-SFC  
**Full Title:** *Network-Aware Formation, Placement, and Optimization of Microservice Chains Across Kubernetes Edge Worker Nodes*  
**Document Status:** `REVISED` (Pre-Phase 3 Alignment — Awaiting Human Review)

---

## 1. Project Vision

PRISM-SFC aims to develop an intelligent, predictive, and SLO-constrained orchestration framework for **network-aware formation, placement, and optimization of ordered application microservice chains** across **heterogeneous Kubernetes edge worker nodes**.

In PRISM-SFC, a **Service Function Chain (SFC)** / **microservice chain** is defined as an **ordered sequence of interdependent application microservices** (e.g., `Order Service -> Inventory Service -> Payment Service`) derived from an application's Directed Acyclic Graph (DAG) within the **E-commerce + Digital Payment Ecosystem**. Each microservice runs as a container inside its own Kubernetes pod; placing pods across heterogeneous edge worker nodes incurs inter-node network latency, bandwidth, and congestion costs.

---

## 2. Motivation

Modern cloud-native applications in domains such as **E-commerce + Digital Payment** are decomposed into DAG-structured microservices deployed across heterogeneous Kubernetes edge worker nodes. In practice, default Kubernetes scheduling (`kube-scheduler`) focuses primarily on node CPU/memory availability and ignores:
- **Complete Microservice-Chain Latency:** Placing individual pods without considering the end-to-end latency of ordered microservice chains across inter-node links.
- **Dynamic Edge Network Conditions:** Time-varying inter-node latency, bandwidth, and congestion that cause SLO violations when schedulers react only after degradation occurs.
- **Migration Overhead:** Uncoordinated rescheduling that triggers excessive pod migrations without weighing migration cost against SLO gains.

---

## 3. Broad Problem Statement

Given a Kubernetes edge computing environment with heterogeneous worker nodes interconnected by capacity- and latency-constrained network links, and an **E-commerce + Digital Payment** application modeled as a DAG with derived ordered microservice chains and end-to-end SLOs:

> **How can an orchestrator form ordered microservice chains from an application DAG, place each microservice pod onto an eligible Kubernetes edge worker node, account for forecasted inter-node network conditions, satisfy end-to-end chain latency and application SLOs, and perform migration-aware rescheduling while guaranteeing complete-chain feasibility?**

### Research Contribution Framing
PRISM-SFC explicitly avoids claiming novelty for individual building-block techniques (DAG scheduling, microservice placement, edge computing, XGBoost, or MAPPO). The contribution centers on the **integrated microservice-chain-aware orchestration model** and its **rigorous experimental evaluation**.

---

## 4. Objectives

1. **Application DAG & Microservice-Chain Modeling (`PROPOSED`):** Represent E-commerce + Digital Payment applications as DAGs (`NetworkX`) and extract meaningful ordered microservice chains from request workflows.
2. **Predictive Network Awareness (`PROPOSED`):** Forecast short-horizon inter-node latency and available bandwidth (`XGBoost`) to inform proactive placement.
3. **Network-Aware & Cooperative Scheduling (`PROPOSED`):** Design a reinforcement learning orchestrator (`PyTorch`; `MAPPO` if justified by the final agent model) for complete-chain placement and migration-aware rescheduling.
4. **Feasibility Validation (`PROPOSED`):** Enforce node resource, bandwidth, and chain-feasibility constraints using `OR-Tools`.
5. **Simulation-First Evaluation (`APPROVED`, `ADR-0003`):** Validate the framework in a deterministic, seeded `SimPy` + `Gymnasium` simulation testbed, with `Kubernetes`, `Prometheus`, and `OpenTelemetry` as planned demonstration/telemetry targets.

---

## 5. Fixed Application Domain & Scope

- **Fixed Application Domain:** **E-commerce + Digital Payment Ecosystem** (e.g., `API Gateway`, `Authentication`, `Product Catalogue`, `Shopping Cart`, `Order Management`, `Inventory`, `Payment Processing`, `Fraud Detection`, `Notification`). No additional demonstration domains are included.
- **In Scope:** Application microservice-chain formation, edge worker node placement, inter-node network-aware scheduling, end-to-end chain latency/SLO enforcement, migration-aware rescheduling, and simulation-first benchmarking.
- **Out of Scope:** Traditional NFV middlebox chains (`Firewall -> IDS/IPS -> DPI`), Network Service Mesh (NSM) tunneling, and production multi-cloud WAN deployment.
