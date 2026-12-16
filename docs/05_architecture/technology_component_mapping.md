# Technology-to-Component Mapping (Phase 4.1)

**Phase:** Phase 4.1 — Technology Mapping

---

| Technology | Mapped Component(s) | Justification | Status |
| :--- | :--- | :--- | :---: |
| **Python** | All core, simulation, ML, optimization, and test modules | Primary language (`ADR-0001`). | `APPROVED WITH VALIDATION` |
| **NetworkX** | DAG & Chain Manager, Network Topology Manager | Represents $G=(V,E)$ and $H=(N,L)$ cleanly. | `APPROVED WITH VALIDATION` |
| **SimPy** | SimPy & Evaluation Engine | Deterministic discrete-event simulation (`ADR-0003`). | `APPROVED WITH VALIDATION` |
| **Gymnasium** | RL Environment Wrapper | Standard `reset`/`step` interface for RL agents. | `APPROVED WITH VALIDATION` |
| **PyTorch** | Scheduler (`MAPPO` / Centralized RL) | Neural policy/critic training and inference. | `APPROVED WITH VALIDATION` |
| **MAPPO** | Primary RL Scheduling Candidate | Cooperative CTDE policy (benchmarked against Centralized RL & heuristics). | `PROPOSED` (Phase 3.6) |
| **XGBoost** | XGBoost Predictor | Short-horizon tabular forecasting of link latency & bandwidth. | `APPROVED WITH VALIDATION` |
| **OR-Tools** | Feasibility & Repair Engine, Exact Baseline | Deterministic constraint validation, bounded repair, and small-scale MILP bounds. | `APPROVED WITH VALIDATION` |
| **Kubernetes** | Future Cluster Adapter | Target single-cluster container orchestration (`ADR-0002`, `ADR-0005`). | `APPROVED` (Blueprint) |
| **Prometheus** | Telemetry & State Aggregator | Target node/pod/link metrics collection (`ADR-0002`). | `APPROVED` (Blueprint) |
| **OpenTelemetry** | Telemetry & State Aggregator | Target distributed chain/request latency tracing (`ADR-0002`). | `APPROVED` (Blueprint) |
| **React + FastAPI** | Experiment Dashboard (Layer I) | Lightweight web UI + REST/WebSocket API for observing/controlling experiments. | `PROPOSED` (Optional UI) |

### Deferred / Removed Technologies
- **Network Service Mesh (NSM):** **Removed** from core scope (`ADR-0002`).
- **Karmada:** **Deferred** as an optional future multi-cluster extension (`ADR-0002`, `ADR-0005`).
