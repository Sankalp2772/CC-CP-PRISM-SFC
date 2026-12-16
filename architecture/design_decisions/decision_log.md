# Architectural and Design Decision Log

This log tracks all significant architectural, modeling, algorithmic, and tooling decisions for **PRISM-SFC**.

> **Governance Rule:** No component should be implemented before its governing decision is reviewed and marked `APPROVED`. Entries marked `PROPOSED` or `REVISED — PROPOSED` await human review.

---

## Decision Index

| ID | Title | Status |
| :--- | :--- | :--- |
| [ADR-0001](#adr-0001-proposed-core-simulation-and-mloptimization-technology-stack) | Core Simulation, ML, and Feasibility Validation Stack | `APPROVED WITH VALIDATION` |
| [ADR-0002](#adr-0002-revised-target-deployment-and-telemetry-stack-reassessing-karmada-and-nsm) | Target Deployment and Telemetry Stack (Reassessing Karmada & NSM) | `APPROVED` |
| [ADR-0003](#adr-0003-simulation-first-validation-scope-with-cloud-native-alignment-blueprint) | Simulation-First Validation Scope | `APPROVED` |
| [ADR-0004](#adr-0004-revised-application-microservice-chain-sfc-framing) | Application Microservice-Chain (SFC) Framing | `APPROVED` |
| [ADR-0005](#adr-0005-kubernetes-edge-worker-nodes-as-primary-infrastructure-multi-cluster-optional) | Single-Cluster Heterogeneous Kubernetes Edge Worker Nodes | `APPROVED` |

---

## [ADR-0001] Core Simulation, ML, and Feasibility Validation Stack

- **Decision ID:** ADR-0001
- **Date:** 2026-12-02 (Updated 2026-12-09)
- **Status:** `APPROVED WITH VALIDATION`
- **Related Component(s):** `src/`, `simulation/`, `baselines/`, `tests/`
- **Chosen Decision:** Use **Python**, **NetworkX** (application DAG & microservice-chain representation), **SimPy** (discrete-event simulation), **Gymnasium** (RL environment), **PyTorch** (RL implementation; **MAPPO** if justified by final agent model), **XGBoost** (network condition prediction), and **OR-Tools** (constraint checking & feasibility validation).

---

## [ADR-0002] Target Deployment and Telemetry Stack (Reassessing Karmada & NSM)

- **Decision ID:** ADR-0002
- **Date:** 2026-12-09 (Revision of 2026-12-02)
- **Status:** `APPROVED` (2026-12-09)
- **Related Component(s):** `deployment/`, `src/monitoring/`
- **Context:** PRISM-SFC's revised focus is **network-aware formation, placement, and optimization of application microservice chains across a single Kubernetes cluster containing heterogeneous edge worker nodes**.
- **Chosen Decision:**
  1. **Retain:** **Kubernetes** (standard pod and Service networking), **Prometheus**, and **OpenTelemetry** (metrics & telemetry).
  2. **Remove as Core Technology:** **Network Service Mesh (NSM)** is removed because application microservice chains communicate via standard Kubernetes pod/Service networking rather than L2/L3 NFV middlebox tunneling.
  3. **Defer:** **Karmada** is deferred because multi-cluster federation is outside the primary scope (`ADR-0005`).

---

## [ADR-0003] Simulation-First Validation Scope

- **Decision ID:** ADR-0003
- **Date:** 2026-12-02
- **Status:** `APPROVED`
- **Chosen Decision:** Conduct primary training, ablation, and baseline benchmarking in a deterministic, seeded `SimPy` + `Gymnasium` simulator aligned with Kubernetes abstractions.

---

## [ADR-0004] Application Microservice-Chain (SFC) Framing

- **Decision ID:** ADR-0004
- **Date:** 2026-12-09 (Revision of 2026-12-02)
- **Status:** `APPROVED` (2026-12-09)
- **Context:** Earlier framing conflated application microservices with NFV middlebox chains (`Firewall -> IDS/IPS -> DPI`).
- **Chosen Decision:** Define **SFC / microservice chain** strictly as an **ordered sequence of interdependent application microservices** (e.g., `Order Service -> Inventory Service -> Payment Service`) derived from an **E-commerce + Digital Payment Ecosystem** DAG.

---

## [ADR-0005] Kubernetes Edge Worker Nodes as Primary Infrastructure

- **Decision ID:** ADR-0005
- **Date:** 2026-12-09
- **Status:** `APPROVED` (2026-12-09)
- **Context:** The revised core objective is placement across heterogeneous Kubernetes edge worker nodes.
- **Alternatives Considered:** (1) Single Kubernetes cluster containing multiple heterogeneous edge worker nodes as primary infrastructure, with multi-cluster federation as an optional future extension; (2) Mandatory multi-cluster geo-distributed federation.
- **Chosen Decision:** Set the primary research environment to **a single Kubernetes cluster containing multiple heterogeneous edge worker nodes**. Multi-cluster federation is a possible future extension and is not part of the mandatory core implementation or evaluation.

---

## Open Design Decisions for Phase 3

The following architectural and modeling decisions remain **OPEN** and are deferred to Phase 3:
1. **MAPPO Agent Decomposition:** Agent mapping and centralized critic structure.
2. **Algorithm Selection:** Whether MAPPO is preferable to alternative scheduling algorithms.
3. **Feasibility Enforcement:** Action masking versus OR-Tools repair or hybrid feasibility enforcement.
4. **XGBoost Configuration:** Prediction horizon and telemetry freshness thresholds.
5. **Mathematical Formulation:** Exact optimization formulation and objective weights.
