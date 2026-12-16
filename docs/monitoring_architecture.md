# PRISM-SFC Phase 6.8 — Monitoring Architecture

**Status:** `PHASE 6.8 — APPROVED`

## 1. FastAPI Backend (`src/api/`)
- **`SimulationController` (`src/api/state.py`)**: Thread-safe wrapper around `ClusterManager`, `build_ecommerce_dag()`, and `IntegratedOrchestrator`, using bounded `deque(maxlen=200)` history buffers.
- **REST Endpoints (`src/api/app.py`)**:
  - `GET /health`, `GET /docs` (OpenAPI)
  - `GET /api/status`, `/api/infrastructure`, `/api/application`, `/api/forecasts`, `/api/scheduling/history`, `/api/migrations`, `/api/performance`, `/api/snapshot`
  - `POST /api/control/start`, `/pause`, `/resume`, `/reset`, `/step`, `/scheduler`, `/initial-placement`, `/reschedule`, `/fault/node`
- **WebSocket (`WS /ws/telemetry`)**: Streams authoritative `get_snapshot()` JSON frames every `1.0 s`, with REST `/api/snapshot` recovery on reconnect.

## 2. React TypeScript Frontend (`frontend/`)
- 7 views: Overview, Topology, Placement & DAG (highlighting detached async `notification`), Forecasting (distinguishing observed vs. predicted), Feasibility, Migrations, and Workflow SLOs (Browsing, Order, Payment).
- Simulation-first monitoring only; no live Kubernetes pod/Prometheus integration is claimed in this phase.
