# PRISM-SFC

**Network-Aware Formation, Placement, and Optimization of Microservice Chains Across Kubernetes Edge Worker Nodes**

**Status:** `PHASE 7 — COMPLETE`

## Overview
PRISM-SFC is a simulation-first orchestration framework for placing and rescheduling DAG-based application microservice chains (E-commerce + Digital Payment Ecosystem, 9 microservices, 3 synchronous workflows + detached asynchronous `notification`) across heterogeneous Kubernetes edge worker nodes.

## Implemented Components
- **Application & Infrastructure (`src/application_model/`, `src/infrastructure/`, `simulation/`):** 9-microservice DAG, 5-node heterogeneous edge topology, SimPy discrete-event queueing.
- **Forecasting (`src/forecasting/`):** Causal feature engineering, XGBoost + persistence selection.
- **Schedulers (`src/schedulers/`, `src/rl/`):** `B1`–`B5` heuristics, 9-agent `MAPPO`, `CentralizedPPO`.
- **Feasibility & Repair (`src/feasibility/`):** Deterministic global validation + OR-Tools CP-SAT bounded Hamming-distance repair.
- **Orchestration (`src/orchestration/`):** `IntegratedOrchestrator`, `ReschedulingController`, `TransactionalMigrationManager`.
- **Monitoring & Kubernetes (`src/api/`, `frontend/`, `src/kubernetes_adapter/`):** FastAPI + WebSocket + React dashboard; opt-in `KubernetesAdapter` (simulation mode default; live-cluster execution not yet validated).

## Quick Start
```powershell
# 1. Run full Python test suite (66 tests)
.\.venv\Scripts\python.exe -m pytest -v

# 2. Run frontend tests & production build
cd frontend && npm test && npm run build

# 3. Launch monitoring backend & dashboard
.\.venv\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000
cd frontend && npm run dev
```

## Final Documentation
- [Final Research Report](docs/final/PRISM_SFC_Final_Research_Report.md)
- [Architecture](docs/final/architecture.md)
- [Implementation Guide](docs/final/implementation_guide.md)
- [Experimental Methodology](docs/final/experimental_methodology.md)
- [Research Questions & Evidence](docs/final/research_questions.md)
- [Limitations & Future Work](docs/final/limitations_and_future_work.md)
- [Reproducibility Guide](docs/final/reproducibility_guide.md)
- [Phase 7 Delivery Report](docs/final/PHASE_7_FINAL_DELIVERY_REPORT.md)
