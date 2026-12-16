# PRISM-SFC System Model Assumptions and Open Questions

**Phase:** Phase 3.1 — System Model Definition

---

## 1. Established Baseline Facts (Approved ADRs)
- Single Kubernetes cluster with heterogeneous edge worker nodes (`ADR-0005`).
- Standard Kubernetes pod and Service networking; NSM removed; Karmada deferred (`ADR-0002`).
- SFCs are ordered application microservice chains derived from the E-commerce + Digital Payment DAG (`ADR-0004`).
- Simulation-first validation (`ADR-0003`).

## 2. Modeling Assumptions
- **ASM-01:** Application microservices are stateless-migratable in the initial model (persistent state externalized).
- **ASM-02:** Intra-node pod communication incurs negligible network delay compared to inter-node communication.
- **ASM-03:** Telemetry is observable at discrete intervals with potential staleness requiring fallback.
- **ASM-04:** Illustrative node capacities (4–6 nodes) and symbolic workload/SLO parameters will be instantiated in Phase 4 experimental configs.

## 3. Unresolved Questions (Deferred to Phase 3.2 & Later)
1. Exact mathematical formulation of end-to-end chain latency, bandwidth sharing, and migration cost (`Phase 3.2`).
2. MAPPO agent decomposition and whether MAPPO outperforms alternative RL/heuristic schedulers (`Phase 3.2+`).
3. Feasibility enforcement mechanism: action masking, OR-Tools repair, or hybrid (`Phase 3.2+`).
4. XGBoost prediction horizon, feature window, and staleness threshold (`Phase 3.2+`).
