# Architecture-to-Requirements Traceability Matrix (Phase 4.2–4.3)

| Phase 2 Req | Acceptance Criteria | Phase 3 Math Model | Phase 4 Architecture Component(s) | Interface(s) |
| :--- | :--- | :--- | :--- | :--- |
| `FR-01`, `FR-02` | `AC-01.1–02.2` | $G=(V,E), C_w$ | DAG & Chain Manager | Application DAG, Microservice Chain |
| `FR-03` | `AC-03.1–03.2` | $N, L, P(u,v)$ | Infrastructure & Network Manager | Infrastructure State |
| `FR-04` | `AC-04.1–04.2` | $\text{stale}_l(t)$ | Telemetry & State Aggregator | Network Telemetry |
| `FR-05` | `AC-05.1–05.2` | $\hat{d}_l, \hat{B}_l^{\text{avail}}$ | XGBoost Predictor | Network Forecast |
| `FR-06`, `FR-10` | `AC-06.1–06.2`, `AC-10.1` | $x_{i,n}(t)$ | Scheduler (MAPPO / Baselines) | Scheduler Observation, Candidate Placement |
| `FR-07`, `FR-08`, `FR-09` | `AC-07.1–09.2` | Priority 1 & 2 constraints | Feasibility & Repair Engine (`OR-Tools`) | Feasibility Result |
| `FR-11`, `FR-12` | `AC-11.1–12.1` | $m_i(t), \Delta_{\text{hyst}}$ | Migration Manager, Orchestration Mgr | Migration Request/Result, Placement Decision |
| `FR-13`, `FR-14` | `AC-13.1–14.2` | 16 metrics (`metric_dictionary.md`) | SimPy & Evaluation Engine | Experiment Metrics |
| `NFR-01`–`NFR-11` | Measurable/Qualitative | Constrained optimization | All layers (modular, seeded, masked) | All 18 data contracts |

**Traceability Audit:** Every Phase 2 functional requirement (`FR-01`–`FR-14`) and non-functional requirement (`NFR-01`–`NFR-11`) maps cleanly to at least one Phase 4 component and interface; zero unmapped requirements remain.
