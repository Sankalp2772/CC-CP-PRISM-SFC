# PRISM-SFC Requirements Review (Revised Phase 2 Quality Gate)

**Phase:** Phase 2 — System Requirements Engineering  
**Status:** `REVISED — AWAITING HUMAN REVIEW AND APPROVAL`

---

## 1. Review Findings

- **NFV/CNF Framing Removed:** All outdated NFV middlebox (`Firewall -> IDS -> DPI`), CNF, and NSM requirements have been replaced with **application microservice-chain formation and edge-node placement** in the **E-commerce + Digital Payment Ecosystem**.
- **Ambiguous / Open Items:** `FR-10` (*Cooperative Scheduling Coordination*) remains intentionally algorithm-agnostic until Phase 3 confirms whether `MAPPO` is justified by the final agent model.
- **Unmeasurable / TBD Thresholds:** Quantitative targets in `NFR-01`–`NFR-03` and `NFR-08` remain `TBD` pending Phase 4–6 benchmarking.
- **Testable Acceptance Criteria:** All 24 acceptance criteria (`AC-01.1`–`AC-14.2`) are binary or bound-checkable in unit/integration tests.
- **Simulation Scope:** All 14 FRs can be validated in `SimPy`; live Kubernetes/Prometheus/OpenTelemetry execution remains deferred to optional Phase 7 alignment (`ADR-0002`, `ADR-0003`).

---

## 2. Unresolved Design Decisions for Human Approval Before Phase 3

1. **Primary Infrastructure Scope (`ADR-0005`):** Single-cluster heterogeneous Kubernetes edge worker nodes vs. optional multi-cluster extension.
2. **Technology Stack Revision (`ADR-0002`):** Removal of NSM as a core requirement and deferral of Karmada.
3. **Microservice-Chain SFC Framing (`ADR-0004`):** Formal approval of application microservice-chain definition.
4. **MAPPO Justification & Agent Decomposition:** Whether cooperative MARL (`MAPPO`) is justified by the final Phase 3 formulation.
5. **Feasibility Enforcement & Forecast Horizon:** Action masking vs. OR-Tools repair, and XGBoost prediction horizon.
