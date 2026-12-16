# PRISM-SFC Project Rules and Engineering Governance

This document defines mandatory engineering, research, and workflow rules for **PRISM-SFC**. All contributors and automated assistants must adhere to these rules throughout the project lifecycle.

---

## 1. Workspace and File Organization

1. **Workspace Containment:** Keep all project-related files strictly inside this workspace (`PRISM-SFC/`). Do not scatter project artifacts in temporary or external system directories.
2. **Modular Architecture:** Follow a clean, modular, and maintainable software architecture with explicit boundaries between responsibilities.
3. **No Duplicate Implementations:** Do not create duplicate implementations of models, utilities, metrics, schedulers, or configuration loaders. Refactor and reuse shared abstractions.
4. **Separation of Concerns:** Keep **simulation** (`simulation/`), **AI/ML models & core orchestration logic** (`src/`), **mathematical optimization** (`src/optimization/`), **baselines** (`baselines/`), and **deployment manifests** (`deployment/`) logically separated.
5. **Configuration Separation:** Keep experiment, model, network, and cluster configurations (`configs/`) separate from source code (`src/`). Avoid hardcoding hyperparameters, topology parameters, or SLO thresholds in code.

## 2. Design Before Implementation

6. **Design Approval Gate:** Do not implement components, algorithms, or infrastructure manifests before their corresponding design is documented and explicitly approved.
7. **Decision Documentation:** Document all important architectural, modeling, and algorithmic decisions in [architecture/design_decisions/decision_log.md](file:///d:/CC%20Course%20Project/PRISM-SFC/architecture/design_decisions/decision_log.md) with context, alternatives, justification, and status.
8. **Preserve Approved Decisions:** Preserve existing approved decisions unless explicitly revised through a formal update to the decision log.
9. **Confirm Major Changes:** Ask before performing destructive operations (e.g., deleting data, resetting experiment logs, overwriting existing work) or making major architectural changes.

## 3. Code Quality and Dependencies

10. **Python Standards:** Python is the primary programming language. Use explicit type hints (`typing` / PEP 484+) and meaningful docstrings across modules, classes, and functions.
11. **Minimal Dependencies:** Use Python virtual environments and disciplined dependency management. Do not introduce unnecessary or unapproved third-party dependencies.
12. **Unit Testing:** Write unit tests in `tests/` for all important components (graph models, constraint checkers, reward functions, forecasting interfaces, optimization wrappers, and environment transitions).

## 4. Research Integrity and Reproducibility

13. **Honest Novelty Framing:** Never claim that individual techniques (such as DAG scheduling, microservice placement, edge computing, MAPPO, or XGBoost) are novel. Frame contributions accurately around the integrated microservice-chain-aware orchestration model, constraint/feasibility integration, and empirical evaluation.
14. **Reproducibility:** Record all experiment parameters, software/environment versions, dataset/workload specs, and random seeds for every experimental run in `experiments/` and `configs/`.
15. **No Fabricated Results:** Never fabricate, extrapolate, or alter experimental results, plots, metrics, or benchmark comparisons.
16. **No Unverified Claims:** Never claim an algorithm, optimization model, or pipeline works without implementing and executing appropriate verification tests and reporting the exact observed scope and results.
