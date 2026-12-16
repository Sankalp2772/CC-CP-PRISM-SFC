# PRISM-SFC Research Contribution and Novelty Assessment (Revised)

---

## 1. Critical Assessment

- **Scope Feasibility:** Focusing on **application microservice chains across heterogeneous Kubernetes edge worker nodes** within the **E-commerce + Digital Payment Ecosystem** (simulation-first via `SimPy` + `Gymnasium`, with `OR-Tools` feasibility validation and `XGBoost` network forecasting) is well-scoped for an academic semester project.
- **Novelty Discipline:** PRISM-SFC does **not** claim that DAG scheduling, microservice placement, edge computing, `XGBoost`, or `MAPPO` are individually novel.
- **Measurable Validation:** Simulation enables controlled, seeded experiments measuring end-to-end chain latency, application P95 latency, SLO violation rate, acceptance ratio, resource/network utilization, prediction accuracy (MAE/RMSE), migration overhead, and placement stability.

---

## 2. Novelty Taxonomy

1. **Novel Algorithmic Contribution (Not Claimed as Breakthrough):** Uses established techniques (`XGBoost`, `PyTorch` RL / `MAPPO` if justified, `OR-Tools`), with any customization limited to domain-specific state/chain encoding and feasibility masking.
2. **Novel Integration / Orchestration Contribution:** Unifying **application DAG chain formation**, **proactive inter-node network forecasting**, **complete-chain pod placement across Kubernetes edge worker nodes**, **feasibility validation**, and **migration-aware rescheduling** under end-to-end SLOs.
3. **Experimental Contribution:** A reproducible, seeded simulation benchmark comparing complete-chain predictive placement against chain-blind, reactive (non-predictive), migration-unaware, and optimization baselines.
