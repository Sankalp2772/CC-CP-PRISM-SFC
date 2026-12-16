# PRISM-SFC Use Cases and Workflows (Revised)

**Phase:** Phase 2 — System Requirements Engineering  
**Domain:** E-commerce + Digital Payment Ecosystem across Kubernetes Edge Worker Nodes (`UC-01`–`UC-10`)

---

## Core Orchestration Workflow

```mermaid
flowchart TD
    A["Submit E-commerce DAG + Chain SLOs"] --> B{"Valid DAG & Chains? (FR-01, FR-02)"}
    B -- No --> R1["Reject with Validation Error (UC-08)"]
    B -- Yes --> C["Normalize & Forecast Inter-Node Network (FR-04, FR-05)"]
    C --> D["Complete-Chain Pod Placement & BW Check (FR-06, FR-07, FR-10)"]
    D --> E{"Chain & App SLOs Feasible? (FR-08)"}
    E -- No --> R2["Reject Request & Log Reason (FR-09, UC-08)"]
    E -- Yes --> F["Admit & Generate SchedulerOutput (FR-09, FR-12)"]
    F --> G["Monitor Runtime SLOs & Feedback (FR-13)"]
```

---

## UC-01: Submit an E-commerce Application DAG
- **Primary Actor:** Application Owner / Workload Submitter
- **Preconditions:** Edge infrastructure (`FR-03`) is initialized.
- **Trigger:** Submitter sends `ApplicationDAGSpec`.
- **Main Success Flow:** Validate DAG (`FR-01`), extract chains (`FR-02`), forecast network (`FR-05`), place pods (`FR-06`), verify SLOs (`FR-08`), admit (`FR-09`), and output `SchedulerOutput` (`FR-12`).
- **Alternative Flows:** Invalid DAG or infeasible SLO triggers `UC-08`.
- **Postconditions:** Pods are placed on edge worker nodes; capacities updated.

## UC-02: Form and Optimize Ordered Microservice Chains
- **Primary Actor:** PRISM-SFC Orchestration Controller
- **Preconditions:** Validated `ApplicationDAGSpec` (`FR-01`).
- **Trigger:** DAG contains multiple paths/branches (e.g., `Order Management -> Inventory -> Payment Processing -> Fraud Detection`).
- **Main Success Flow:** Extract ordered chains (`FR-02`), evaluate complete-chain latency and bandwidth (`FR-06`, `FR-07`), and place pods to minimize end-to-end chain latency.
- **Alternative Flows:** Disconnected or invalid chain definitions trigger `UC-08`.
- **Postconditions:** Complete microservice chains are mapped to eligible edge nodes.

## UC-03: Generate a Complete-Chain Placement Plan
- **Primary Actor:** PRISM-SFC Orchestration Controller
- **Preconditions:** Validated DAG/chains (`FR-01`, `FR-02`) and active forecasts (`FR-05`).
- **Trigger:** Admission pipeline requests a placement.
- **Main Success Flow:** Coordinate pod-to-node assignments (`FR-06`, `FR-10`), check link bandwidth (`FR-07`) and SLOs (`FR-08`), and compile `SchedulerOutput` (`FR-12`).
- **Alternative Flows:** Infeasible plans trigger `UC-08`.
- **Postconditions:** Deterministic execution plan is ready.

## UC-04: Handle Changing Inter-Node Network Conditions
- **Primary Actor:** Network Telemetry Source / Controller
- **Preconditions:** Active E-commerce pods are running across edge nodes.
- **Trigger:** Inter-node link latency spikes or available bandwidth drops (`FR-04`).
- **Main Success Flow:** Normalize telemetry (`FR-04`), forecast short-horizon degradation (`FR-05`), and trigger migration-aware rescheduling (`UC-07`) if chain SLOs are threatened.
- **Alternative Flows:** Stale telemetry triggers conservative fallback (`FR-04`, `FR-05`).
- **Postconditions:** Proactive rescheduling preserves chain SLOs.

## UC-05: Handle a Sudden Workload Burst
- **Primary Actor:** Application Owner / Workload Submitter
- **Preconditions:** Existing workloads are running.
- **Trigger:** Spike in incoming checkout/payment DAG requests.
- **Main Success Flow:** Distribute new pods across underutilized edge nodes (`FR-06`, `FR-10`) while admitting only SLO-feasible requests (`FR-08`, `FR-09`).
- **Alternative Flows:** Excess requests failing `FR-08` are rejected (`UC-08`).
- **Postconditions:** Admitted chains maintain SLO compliance.

## UC-06: Handle Edge Node Resource Exhaustion
- **Primary Actor:** Edge Worker Nodes
- **Preconditions:** One or more edge nodes reach CPU/memory limits.
- **Trigger:** Node `cpu_available` or `memory_available` drops below demand.
- **Main Success Flow:** Exclude saturated nodes (`FR-03`), place pods on alternative eligible nodes (`FR-06`), or reject if no feasible placement exists (`UC-08`).
- **Alternative Flows:** None.
- **Postconditions:** Zero node capacity overflows (`NFR-05`).

## UC-07: Perform Migration-Aware Rescheduling
- **Primary Actor:** PRISM-SFC Orchestration Controller
- **Preconditions:** Runtime SLO degradation or predicted link congestion (`FR-05`, `FR-13`).
- **Trigger:** SLO violation alert or predicted degradation.
- **Main Success Flow:** Evaluate target placements (`FR-06`), verify net SLO benefit outweighs migration overhead (`FR-11`), and emit `MigrationPlan` (`FR-12`).
- **Alternative Flows:** If overhead outweighs benefit, retain current placement (no-op).
- **Postconditions:** Unnecessary migrations are avoided; post-migration state is feasible.

## UC-08: Reject an Infeasible Request
- **Primary Actor:** PRISM-SFC Orchestration Controller
- **Preconditions:** Request submitted (`UC-01`).
- **Trigger:** Validation failure (`FR-01`, `FR-02`) or SLO/resource infeasibility (`FR-08`).
- **Main Success Flow:** Set `admission_decision = "REJECTED"` with `rejection_reason` (`FR-09`), leave cluster state unchanged, and log event (`FR-13`, `FR-14`).
- **Alternative Flows:** None.
- **Postconditions:** Existing SLOs and cluster integrity are preserved.

## UC-09: Monitor Chain and Application SLO Compliance
- **Primary Actor:** Monitoring and Metrics System
- **Preconditions:** Workloads are executing.
- **Trigger:** Monitoring interval or request completion.
- **Main Success Flow:** Record all 13 core metrics (`FR-13`) and feed SLO alerts to Controller.
- **Alternative Flows:** None.
- **Postconditions:** Complete telemetry is archived.

## UC-10: Run a Reproducible Evaluation Experiment
- **Primary Actor:** Researcher
- **Preconditions:** Configs and random seeds are defined in `configs/`.
- **Trigger:** Experiment run launched.
- **Main Success Flow:** Load config and seeds (`FR-14`, `NFR-04`), execute simulation (`UC-01`–`UC-09`), and archive results in `experiments/` and `results/`.
- **Alternative Flows:** Invalid config aborts before execution.
- **Postconditions:** Experiment is 100% reproducible.
