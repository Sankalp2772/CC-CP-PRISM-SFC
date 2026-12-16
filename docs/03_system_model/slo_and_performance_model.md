# PRISM-SFC SLO and Performance Model

**Phase:** Phase 3.1 — System Model Definition  
**Note:** Final numerical SLO thresholds are experimental design parameters (`TBD` in Phase 4/6) and are not invented here.

---

## 1. Workflow-Level SLO Framing

SLO satisfaction is a **primary performance requirement, not merely another metric**. An SLO applies to the **complete request workflow / microservice chain**, not to isolated microservices: a chain can violate its end-to-end SLO even when every individual pod meets its local CPU/processing target if inter-node communication delays accumulate across hops.

---

## 2. Core SLO and Performance Concepts

- **End-to-End Chain Latency ($L_C$):** Sum of pod processing latencies and inter-node communication latencies across all hops of ordered microservice chain $C$.
- **Maximum Acceptable Workflow Latency ($L_C^{\max}$ / $D_{\text{app}}$):** Upper latency bound (deadline) for chain $C$ or application DAG $G_{\text{app}}$ (parameterized per workflow in experimental design).
- **Application P95 Latency:** 95th-percentile critical-path latency across admitted requests in an evaluation window.
- **Request Success and Acceptance:** A request is admitted only if hard node/link capacities and pre-admission SLO feasibility hold. Request acceptance ratio cannot be optimized independently of SLO compliance.
- **SLO Violation Conditions:** An admitted request incurs an SLO violation if its observed end-to-end chain latency exceeds $L_C^{\max}$ or if its overall DAG critical-path latency exceeds $D_{\text{app}}$.
