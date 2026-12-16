# PRISM-SFC Functional Requirements (Revised)

**Phase:** Phase 2 — System Requirements Engineering  
**Requirement Count:** 14 Core Functional Requirements (`FR-01` through `FR-14`)  
**Priority Distribution:** 14 `Must`, 0 `Should`, 0 `Could`  
**Acceptance Criteria Count:** 24 testable acceptance criteria (`AC-01.1` through `AC-14.2`)

---

### FR-01: Application DAG Ingestion and Validation
- **Description:** The system shall ingest E-commerce + Digital Payment application specifications modeled as Directed Acyclic Graphs (DAGs) of microservices and validate acyclicity and resource completeness.
- **Rationale:** Cyclic or incomplete DAGs cause undefined chain formation and scheduling failures.
- **Inputs:** `ApplicationDAGSpec`.
- **Expected Outputs:** Validated DAG representation or structured rejection error.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-01.1`: Valid DAGs with positive CPU/memory demands and deadlines are ingested preserving all nodes and edges.
  - `AC-01.2`: Cyclic graphs or missing/non-positive resource fields are rejected with a descriptive error.
- **Dependencies:** None.

### FR-02: Microservice-Chain Formation and Validation
- **Description:** The system shall identify and validate ordered application microservice chains (SFCs) from the application DAG's paths, branches, and request workflows.
- **Rationale:** A DAG may contain multiple branches; complete-chain optimization requires explicit ordered microservice sequences.
- **Inputs:** Validated `ApplicationDAGSpec` (`FR-01`), workflow/chain definitions.
- **Expected Outputs:** Validated list of ordered `MicroserviceChain` objects or validation error.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-02.1`: Every extracted microservice chain forms a valid directed path in the application DAG with defined chain-level SLOs.
  - `AC-02.2`: Chains referencing non-existent microservices or disconnected edges are rejected.
- **Dependencies:** `FR-01`.

### FR-03: Edge Infrastructure Representation
- **Description:** The system shall maintain an accurate model of heterogeneous Kubernetes edge worker nodes (CPU/memory capacity and availability) and inter-node network links (latency, bandwidth capacity, available bandwidth, congestion).
- **Rationale:** Network-aware complete-chain placement requires synchronized compute and link state.
- **Inputs:** `EdgeInfrastructureSpec` and runtime state updates.
- **Expected Outputs:** Updated edge cluster topology model.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-03.1`: Node and link capacities match input specs and update deterministically on pod placement, migration, or termination.
  - `AC-03.2`: Unavailable nodes or down links are excluded from candidate pools.
- **Dependencies:** None.

### FR-04: Telemetry Collection and Normalization
- **Description:** The system shall collect, timestamp-align, and normalize inter-node network and edge-node resource telemetry, flagging stale or missing data.
- **Rationale:** Reliable prediction and scheduling require bounded inputs and safe fallback on stale telemetry.
- **Inputs:** Raw `TelemetryRecord` streams.
- **Expected Outputs:** Normalized telemetry state and staleness flags.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-04.1`: Valid telemetry records are normalized without NaN/Inf values.
  - `AC-04.2`: Telemetry exceeding the staleness threshold is flagged and triggers fallback handling.
- **Dependencies:** `FR-03`.

### FR-05: Network Condition Prediction
- **Description:** The system shall forecast short-horizon inter-node link latency and available bandwidth (and congestion indicators) from historical telemetry.
- **Rationale:** Enables proactive pod placement before link degradation causes chain SLO violations.
- **Inputs:** Normalized telemetry history (`FR-04`), forecast horizon.
- **Expected Outputs:** `PredictionOutput` per inter-node link.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-05.1`: Predictor outputs finite predicted latency and available bandwidth for active links.
  - `AC-05.2`: Insufficient or stale history triggers safe baseline fallback with a logged flag.
- **Dependencies:** `FR-04`.

### FR-06: Complete-Chain Microservice Pod Placement
- **Description:** The system shall assign each microservice pod in the DAG/chains to an eligible Kubernetes edge worker node while optimizing complete-chain communication latency and respecting node CPU/memory capacities.
- **Rationale:** Core PRISM-SFC objective: optimize complete microservice chains rather than isolated pods.
- **Inputs:** Validated DAG & chains (`FR-01`, `FR-02`), edge infrastructure (`FR-03`), network predictions (`FR-05`).
- **Expected Outputs:** Pod-to-edge-node placement mapping.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-06.1`: Every microservice pod is assigned to exactly one active edge worker node.
  - `AC-06.2`: Total CPU and memory of co-located pods on any node never exceed node capacity.
- **Dependencies:** `FR-01`, `FR-02`, `FR-03`, `FR-05`.

### FR-07: Network Bandwidth and Congestion Awareness
- **Description:** The system shall account for inter-node link bandwidth capacities and congestion when placing communicating microservices in a chain, preventing link oversubscription.
- **Rationale:** Co-locating or placing pods across saturated links degrades inter-microservice communication latency.
- **Inputs:** Pod placements (`FR-06`), chain traffic rates, link capacities (`FR-03`).
- **Expected Outputs:** Link bandwidth allocations and congestion-aware routing/placement validation.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-07.1`: Total allocated bandwidth on any inter-node link never exceeds usable link capacity.
- **Dependencies:** `FR-03`, `FR-06`.

### FR-08: End-to-End Chain Latency and SLO Feasibility Checking
- **Description:** The system shall evaluate whether a candidate placement satisfies both complete-chain end-to-end latency SLOs and application-level deadlines.
- **Rationale:** SLO satisfaction is a primary requirement; infeasible plans must not be admitted.
- **Inputs:** Candidate placements (`FR-06`), bandwidth/link latencies (`FR-07`, `FR-03`/`FR-05`), application and chain SLOs.
- **Expected Outputs:** Boolean `slo_feasible` status and violation diagnostics.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-08.1`: Any plan exceeding application deadline or chain-level latency SLO is marked infeasible.
  - `AC-08.2`: A plan satisfying all node, link, and SLO constraints is marked feasible.
- **Dependencies:** `FR-06`, `FR-07`.

### FR-09: Admission Control
- **Description:** The system shall admit a request only if a feasible complete-chain placement exists, and safely reject infeasible requests with explicit reasons.
- **Rationale:** Prevents admitting workloads that violate SLOs or overload edge nodes.
- **Inputs:** Feasibility check (`FR-08`), `ApplicationDAGSpec`.
- **Expected Outputs:** `AdmissionDecision` (`ADMITTED` or `REJECTED` with `RejectionReason`).
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-09.1`: Infeasible or invalid requests are rejected with a non-empty reason and leave cluster state unchanged.
  - `AC-09.2`: Admitted requests pass `FR-08` at admission time.
- **Dependencies:** `FR-01`, `FR-02`, `FR-08`.

### FR-10: Cooperative Scheduling Coordination
- **Description:** The system shall coordinate placement decisions across edge worker nodes/agents so local resource and network choices align with global complete-chain SLOs.
- **Rationale:** Supports scalable cooperative RL scheduling if justified by the final Phase 3 agent model.
- **Inputs:** Edge node states, network predictions, pending chains.
- **Expected Outputs:** Globally consistent pod placement decisions.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-10.1`: Coordinated decisions produce conflict-free pod-to-node assignments without double-allocating node or link capacity.
- **Dependencies:** `FR-03`, `FR-06`, `FR-07`.

### FR-11: Migration-Aware Rescheduling
- **Description:** The system shall evaluate and execute simulation-level pod migrations when network conditions, workloads, or node availability degrade chain SLOs, while accounting for migration overhead and avoiding unnecessary rescheduling.
- **Rationale:** Balances SLO preservation against migration disruption and thrashing.
- **Inputs:** Runtime SLO feedback (`FR-13`), network forecasts (`FR-05`), current placements, migration cost parameters.
- **Expected Outputs:** `MigrationPlan` or no-op decision.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-11.1`: Migrations occur only when expected SLO/latency benefit outweighs configured migration overhead or when hard constraints are threatened.
  - `AC-11.2`: Post-migration state satisfies all capacity and SLO feasibility constraints (`FR-08`).
- **Dependencies:** `FR-05`, `FR-08`, `FR-13`.

### FR-12: Execution-Plan Generation
- **Description:** The system shall compile admitted placement and migration decisions into a deterministic `SchedulerOutput` execution plan.
- **Rationale:** Decouples orchestration logic from `SimPy` simulation and future Kubernetes adapters.
- **Inputs:** Admitted placements (`FR-06`), bandwidths (`FR-07`), migration plan (`FR-11`).
- **Expected Outputs:** Schema-valid `SchedulerOutput`.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-12.1`: Every admitted request produces a complete, schema-valid `SchedulerOutput`.
- **Dependencies:** `FR-09`, `FR-10`.

### FR-13: Monitoring and Feedback
- **Description:** The system shall record all 16 distinct evaluation metrics defined in [metric_dictionary.md](file:///d:/CC%20Course%20Project/PRISM-SFC/docs/02_requirements/metric_dictionary.md) and feed SLO status back to the controller.
- **Rationale:** Closes the rescheduling loop and enables rigorous experimental evaluation.
- **Inputs:** Simulation / monitoring runtime events.
- **Expected Outputs:** Metric time-series and SLO violation alerts.
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-13.1`: All 16 distinct evaluation metrics are computed and logged accurately per evaluation window.
- **Dependencies:** `FR-12`.

### FR-14: Experiment Logging and Reproducibility
- **Description:** The system shall record random seeds, experiment configurations, workload/topology parameters, algorithm/model configurations, run metadata, and results traceability for every run.
- **Rationale:** Essential for fair baseline comparison and ablation studies.
- **Inputs:** Experiment config, random seeds, runtime logs (`FR-13`).
- **Expected Outputs:** Immutable experiment archive (`experiments/` / `results/`).
- **Priority:** `Must`
- **Acceptance Criteria:**
  - `AC-14.1`: Every run archive records seeds, experiment/workload/topology/model configs, metadata, and links outputs to run ID.
  - `AC-14.2`: Re-running with identical config and seed reproduces identical placements and metrics.
- **Dependencies:** `FR-13`.
