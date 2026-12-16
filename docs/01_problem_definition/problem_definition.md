# PRISM-SFC Problem Definition

**Project:** PRISM-SFC  
**Title:** *Network-Aware Formation, Placement, and Optimization of Microservice Chains Across Kubernetes Edge Worker Nodes*  
**Phase:** Phase 1 — Problem Definition (`REVISED` — Awaiting Human Review)

> **Scope Boundary:** This document defines the revised technical problem, terminology, objectives, research questions, scope, assumptions, limitations, evaluation hypotheses, and metrics. Formal mathematical equations, constraint linearizations, reward functions, and neural network architectures are deferred to Phase 3.

---

## 1. Terminology & Modeling Distinctions

To prevent ambiguity with traditional telecommunications NFV literature, PRISM-SFC establishes the following explicit definitions:

| Term | Definition in PRISM-SFC |
| :--- | :--- |
| **Application DAG** | A Directed Acyclic Graph representing all microservices of an application and their data/control dependencies. A DAG may contain multiple paths and branches. |
| **Microservice Chain / Service Chain / SFC** | An **ordered sequence of interdependent application microservices** participating in a specific request or workflow (e.g., `Order Management -> Inventory -> Payment Processing`). **Distinct from traditional NFV middlebox chains** (`Firewall -> IDS/IPS -> DPI`), which are not the subject of this project. |
| **Kubernetes Pod** | The deployment unit containing a single application microservice container. |
| **Edge Worker Node** | A heterogeneous physical or virtual Kubernetes worker node with finite CPU, memory, and resource capacities hosting pods. |
| **Network Topology** | The communication links interconnecting edge worker nodes, characterized by latency, bandwidth capacity, available bandwidth, and congestion. |
| **Placement Decision** | Mapping each microservice pod in the DAG/chains to an eligible Kubernetes edge worker node. |

---

## 2. Background & Motivation

In the **E-commerce + Digital Payment Ecosystem**, user requests (such as browsing, cart checkout, payment authorization, and fraud screening) traverse ordered chains of containerized microservices (`API Gateway`, `Authentication`, `Product Catalogue`, `Shopping Cart`, `Order Management`, `Inventory`, `Payment Processing`, `Fraud Detection`, `Notification`). When deployed across heterogeneous **Kubernetes edge worker nodes**, pods placed on different nodes communicate over capacity- and latency-constrained network links.

Default Kubernetes scheduling ignores inter-node network latency, link bandwidth, congestion, and end-to-end microservice-chain dependencies. Existing research either schedules individual pods reactively, optimizes compute without complete-chain latency awareness, or focuses on NFV middlebox chains rather than application microservice chains.

---

## 3. Problem Statement

Given a Kubernetes edge computing environment with heterogeneous worker nodes interconnected by dynamic network links, and an E-commerce + Digital Payment application modeled as a DAG with derived ordered microservice chains and end-to-end SLOs:

> **How can an orchestrator (1) identify and represent application microservice dependencies and ordered chains from a DAG, (2) place each microservice pod onto an eligible Kubernetes edge worker node to minimize inter-microservice communication latency across the complete chain, (3) proactively account for forecasted network conditions (latency, bandwidth, congestion) and node resources, (4) satisfy end-to-end chain latency and application SLOs, and (5) perform migration-aware rescheduling while guaranteeing complete-chain feasibility?**

---

## 4. Research Aim & Specific Objectives

**Research Aim:** To design, formalize, simulate, and empirically evaluate a predictive, SLO-constrained, and feasibility-validated orchestration framework for **network-aware formation, placement, and optimization of microservice chains across Kubernetes edge worker nodes**.

**Specific Objectives:**
1. **DAG & Microservice-Chain Representation:** Model the E-commerce + Digital Payment DAG (`NetworkX`) and extract meaningful ordered microservice chains from its branches and flows.
2. **Short-Horizon Network Prediction:** Forecast inter-node link latency and available bandwidth (`XGBoost`, proposed) to enable proactive placement.
3. **Complete-Chain Placement & Cooperative Scheduling:** Optimize pod-to-edge-node placement across complete microservice chains (`PyTorch`; `MAPPO` if justified by the final agent model).
4. **Feasibility Validation:** Enforce node CPU/memory, link bandwidth, and complete-chain feasibility (`OR-Tools`, proposed).
5. **Migration-Aware Rescheduling:** Adapt placements to changing network conditions, workloads, or node availability while bounding migration overhead and avoiding unnecessary rescheduling.
6. **Simulation-First Evaluation:** Benchmark against decoupled, reactive, heuristic, and optimization baselines in a seeded `SimPy` + `Gymnasium` environment aligned with `Kubernetes`, `Prometheus`, and `OpenTelemetry`.

---

## 5. Research Questions

- **RQ1 (Complete-Chain vs. Node-Local Placement):** To what extent does complete-chain-aware microservice placement reduce end-to-end chain latency and application P95 latency compared to chain-blind or single-microservice placement baselines?
- **RQ2 (Predictive Network Awareness):** How significantly does short-horizon prediction of inter-node latency and available bandwidth improve SLO compliance and reduce unnecessary migrations under dynamic network conditions?
- **RQ3 (Feasibility & Scalability):** Can a feasibility-validated RL orchestrator consistently produce valid complete-chain placements while scaling better than exact optimization (`OR-Tools`) across larger edge topologies?
- **RQ4 (Migration Stability):** How effectively does migration-aware rescheduling balance SLO preservation against microservice migration overhead and placement stability?

---

## 6. Scope, Assumptions, and Limitations

- **Scope:** Simulation-first validation (`ADR-0003`) of **E-commerce + Digital Payment** DAG microservice chains across heterogeneous Kubernetes edge worker nodes. Multi-cluster federation (`Karmada`) is deferred as an optional extension (`ADR-0005`, `PROPOSED`); `NSM` is not retained.
- **Assumptions:** Applications form valid DAGs; inter-node network metrics are observable at discrete intervals; containerized microservices incur bounded migration overhead.
- **Limitations:** Discrete-event simulation approximates real kernel/CNI jitter; exact `OR-Tools` bounds scale only to small/medium topologies; no standalone novelty is claimed for XGBoost, MAPPO, or DAG scheduling.

---

## 7. Evaluation Objectives and Metrics

**SLO satisfaction is a primary performance requirement, not merely another metric.** **Request acceptance ratio cannot be optimized independently of SLO compliance.**

| Metric | What It Measures & How It Is Calculated |
| :--- | :--- |
| **End-to-End Microservice-Chain Latency** | Total compute + inter-node network + queuing latency along each ordered microservice chain. |
| **Application P95 Latency** | 95th-percentile end-to-end critical-path latency across admitted DAG requests. |
| **Inter-Microservice Communication Latency** | Network transmission + propagation latency between consecutive microservices in a chain. |
| **Application SLO Violation Rate** | Fraction of admitted requests exceeding application deadline or chain-level SLOs. |
| **Request Acceptance Ratio** | Fraction of incoming requests admitted within hard resource and SLO feasibility bounds. |
| **CPU and Memory Utilization** | Mean and balance of CPU/memory utilization across edge worker nodes. |
| **Network Bandwidth Utilization** | Fraction of usable inter-node link bandwidth consumed by active microservice flows. |
| **Network Congestion** | Degree of link saturation/queuing delay across inter-node links. |
| **Scheduling Decision Time** | Wall-clock time per orchestration decision step. |
| **Prediction MAE / RMSE** | Mean Absolute Error and Root Mean Squared Error of predicted link latency and bandwidth. |
| **Prediction Inference Latency** | Wall-clock time required to generate network condition forecasts per interval. |
| **Microservice Migration Overhead** | Number of pod migrations and associated state-transfer/disruption cost. |
| **Placement Stability & Unnecessary Rescheduling** | Frequency of placement changes and thrashing (oscillatory migrations without sustained SLO gain). |
