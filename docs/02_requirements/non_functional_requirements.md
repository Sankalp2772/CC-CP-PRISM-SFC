# PRISM-SFC Non-Functional Requirements (Revised)

**Phase:** Phase 2 — System Requirements Engineering  
**Note:** Unbenchmarked quantitative thresholds are marked `TBD` (to be established in Phases 4–6). Latency and accuracy metrics are kept strictly separate.

---

## 1. Measurable Non-Functional Requirements

| ID | Category | Requirement | Target / Threshold | Verification Method |
| :--- | :--- | :--- | :--- | :--- |
| **NFR-01** | **Performance** | Mean and P95 **scheduling decision time** per orchestration step shall remain bounded for online simulation responsiveness (distinct from prediction inference latency, inter-microservice communication latency, end-to-end chain latency, and application P95 latency). | `TBD` | Wall-clock timing in simulation |
| **NFR-02** | **Performance** | **Prediction inference latency** per interval shall not bottleneck scheduling, and **prediction MAE/RMSE** on link latency and bandwidth shall be tracked independently. | `TBD` | Predictor benchmark timing & error evaluation |
| **NFR-03** | **Scalability** | The orchestrator and simulator shall scale across increasing numbers of edge worker nodes, DAG sizes, and concurrent microservice chains without crashing. | `TBD` | Stress-test sweeps in SimPy |
| **NFR-04** | **Reproducibility** | Identical configs, workloads, and random seeds shall produce deterministic placements and metrics. | 100% deterministic | Repeated-run diff test |
| **NFR-05** | **Safety & Feasibility** | Admitted plans shall incur zero hard constraint violations (node CPU/memory overflow or link bandwidth oversubscription). | 0 hard violations | Automated constraint-checker tests |
| **NFR-06** | **Observability** | Every placement, rejection, migration, and SLO violation event shall be logged with timestamp and reason. | 100% event coverage | Log schema inspection |
| **NFR-07** | **Fault Tolerance** | Stale or missing telemetry shall trigger safe fallback without crashing the orchestration loop. | 0 unhandled exceptions | Fault-injection tests |
| **NFR-08** | **Maintainability** | Core Python modules shall include PEP 484 type hints, docstrings, and unit tests (`PROJECT_RULES.md`). | `TBD` | Type checks + `pytest` |

---

## 2. Qualitative Design Goals

- **NFR-09 (Modularity):** Strict separation between `simulation/`, `src/`, `baselines/`, `configs/`, and `deployment/`.
- **NFR-10 (Extensibility):** Pluggable interfaces for schedulers, predictors, and E-commerce DAG workload generators.
- **NFR-11 (Security Considerations):** Validate all external JSON/config inputs; no hardcoded credentials.
