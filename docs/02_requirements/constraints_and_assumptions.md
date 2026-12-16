# PRISM-SFC System Constraints and Assumptions (Revised)

**Phase:** Phase 2 — System Requirements Engineering

---

## 1. Assumptions
1. **A-01 (E-commerce DAG Workloads):** Applications arrive as finite DAGs in the E-commerce + Digital Payment domain with estimable CPU, memory, and processing-time demands.
2. **A-02 (Derived Microservice Chains):** Ordered microservice chains are derivable from the application DAG's paths and request workflows.
3. **A-03 (Discrete Telemetry Intervals):** Node resources and inter-node link metrics are observable at discrete intervals.
4. **A-04 (Containerized Pods):** Each microservice runs as a container inside its own Kubernetes pod on an edge worker node.
5. **A-05 (Simulation-First Fidelity):** `SimPy` provides a faithful, reproducible abstraction of Kubernetes edge worker nodes and network links (`ADR-0003`).

---

## 2. Hard Constraints
1. **HC-01 (DAG Acyclicity):** Every admitted application DAG must be strictly acyclic.
2. **HC-02 (Chain Ordering & Completeness):** Every microservice in a derived chain must be placed and traversed in its specified dependency order.
3. **HC-03 (Node Compute Capacity):** Total CPU and memory of co-located pods on any edge worker node must not exceed available node capacity.
4. **HC-04 (Link Bandwidth Capacity):** Total allocated bandwidth across active inter-node flows on any link must not exceed usable link capacity.
5. **HC-05 (Pre-Admission SLO Feasibility):** Both complete-chain latency SLOs and application deadlines must be verified before admission.
6. **HC-06 (Safe Rejection):** Invalid or infeasible requests must be rejected without mutating active node/link allocations.

---

## 3. Operational Policies
1. **OP-01 (Non-Zero Migration Overhead):** Pod migrations incur non-zero overhead; rescheduling must avoid unnecessary migrations.
2. **OP-02 (Stale Telemetry Fallback):** Stale telemetry must trigger conservative fallback estimates without crashing.
3. **OP-03 (SLO-First Acceptance):** Request acceptance ratio must never be optimized independently of SLO compliance.
4. **OP-04 (Reproducibility):** Every experiment run must record configs, seeds, and run metadata.

---

## 4. Open Design Questions (For Phase 3)
1. **ODQ-01:** Confirm single-cluster heterogeneous edge worker nodes vs. optional multi-cluster extension (`ADR-0005`).
2. **ODQ-02:** Confirm whether cooperative MARL (`MAPPO`) is justified by the final Phase 3 agent model.
3. **ODQ-03:** Exact hard-constraint enforcement mechanism (action masking, OR-Tools repair, or hybrid).
4. **ODQ-04:** Optimal XGBoost forecast horizon and staleness threshold.
