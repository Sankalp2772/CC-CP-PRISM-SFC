# PRISM-SFC Requirements Traceability Matrix (Revised)

**Phase:** Phase 2 — System Requirements Engineering  
**Note:** Module names are traceability placeholders from the Phase 0 directory structure.

---

| Research Objective (`problem_definition.md`) | RQ | Functional Req(s) | NFR(s) | Acceptance Criteria | Future Module (Placeholder) | Evaluation Metric(s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Obj 1:** DAG & Microservice-Chain Modeling | RQ1 | `FR-01`, `FR-02`, `FR-03` | `NFR-05`, `NFR-09` | `AC-01.1–03.2` | `src/application_model/`, `src/sfc_model/`, `src/infrastructure/` | Request acceptance ratio, App SLO violation rate |
| **Obj 2:** Short-Horizon Network Prediction | RQ2 | `FR-04`, `FR-05` | `NFR-02`, `NFR-07` | `AC-04.1–05.2` | `src/prediction/` | Prediction MAE/RMSE, Prediction inference latency, E2E chain latency |
| **Obj 3:** Complete-Chain Placement & Cooperative Scheduling | RQ1, RQ3, RQ4 | `FR-06`, `FR-07`, `FR-10`, `FR-11`, `FR-12` | `NFR-01`, `NFR-03`, `NFR-05`, `NFR-10` | `AC-06.1–07.1`, `AC-10.1–12.1` | `src/agents/`, `src/orchestration/` | E2E chain latency, App P95 latency, Inter-MS latency, CPU/Mem/BW utilization, Congestion, Migration overhead, Placement stability, Scheduling decision time |
| **Obj 4:** Feasibility Validation | RQ3 | `FR-08`, `FR-09` | `NFR-05` | `AC-08.1–09.2` | `src/optimization/` | Request acceptance ratio, App SLO violation rate, Scheduling decision time |
| **Obj 5:** Simulation-First Evaluation & Reproducibility | RQ1–RQ4 | `FR-13`, `FR-14` | `NFR-04`, `NFR-06`, `NFR-08` | `AC-13.1–14.2` | `simulation/`, `src/monitoring/`, `baselines/`, `experiments/`, `results/` | All 16 distinct metrics (`metric_dictionary.md`) |
