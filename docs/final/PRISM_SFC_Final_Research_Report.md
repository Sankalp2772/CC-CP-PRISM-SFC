# PRISM-SFC: Predictive and SLO-Constrained SFC Orchestration of DAG-Based Microservice Chains Across Kubernetes Edge Worker Nodes

**Project:** PRISM-SFC  
**Status:** `PHASE 7 — COMPLETE`  
**Application Domain:** E-commerce + Digital Payment Ecosystem (9 microservices, 3 synchronous workflows + detached asynchronous Notification)  
**Infrastructure Scope:** Single Kubernetes cluster with 5 heterogeneous edge worker nodes (simulation-first validation; scalability tested at 5, 10, 20 nodes)

---

## 1. Abstract
PRISM-SFC is an integrated, simulation-first orchestration framework for placing and rescheduling DAG-based application microservice chains (Service Function Chains, SFCs) across heterogeneous Kubernetes edge worker nodes. The framework unifies: (1) a SimPy-based discrete-event simulation of compute and network queueing, (2) causal network forecasting (XGBoost and persistence selection), (3) five deterministic heuristics (`B1`–`B5`) alongside cooperative Multi-Agent PPO (`MAPPO`) and `CentralizedPPO`, (4) an external OR-Tools CP-SAT global feasibility validator and bounded Hamming-distance repair gate, (5) a transactional make-before-break migration manager, and (6) a FastAPI + React monitoring dashboard with an opt-in Kubernetes adapter. Across five independent seeds (`42–46`), `B4_ChainAware` achieved the lowest mean workflow latency (`17.96 ms`, `100%` pre-repair feasibility), while CP-SAT repair elevated `MAPPO_det` (`88.0% -> 100%`) and `CentralizedPPO_det` (`80.0% -> 100%`) to full post-repair feasibility.

## 2. Introduction and Motivation
Modern edge-cloud applications are composed of interdependent microservices forming Directed Acyclic Graphs (DAGs). Placing pods using resource-only bin-packing ignores inter-node communication latency, shared-link bandwidth contention, and complete-chain Service Level Objectives (SLOs). PRISM-SFC addresses this by integrating network-aware and chain-aware placement with hard mathematical feasibility enforcement.

## 3. Research Problem and Objectives
Given an application DAG $G = (V, E)$ with $|V| = 9$ microservices, a set of synchronous workflows $W$ (Product Browsing, Order Placement, Payment Processing) plus detached asynchronous `notification`, and a heterogeneous edge cluster $N$ connected by capacitated links $L$, determine a placement $x_{i,n} \in \{0,1\}$ that:
1. Satisfies node CPU/memory capacities and availability.
2. Satisfies shared-link bandwidth constraints $B_{\text{existing}, l} + B_{\text{candidate}, l} \le B_{\text{capacity}, l}$.
3. Satisfies complete-chain synchronous workflow SLOs with safety margin $\delta_w$.
4. Minimizes end-to-end latency, resource imbalance, and unnecessary migrations.

## 4. Research Questions (RQ1–RQ8)
- **RQ1:** Does network-aware and chain-aware placement improve complete-workflow latency and SLO compliance compared with resource-only placement?
- **RQ2:** How do `B1`–`B5` heuristics compare under different workload levels and network conditions?
- **RQ3:** Does `MAPPO` or `CentralizedPPO` provide measurable benefits over heuristic scheduling?
- **RQ4:** How effectively does forecasting improve placement decisions under changing network conditions?
- **RQ5:** How much do global feasibility validation and CP-SAT repair contribute to placement safety and scheduling performance?
- **RQ6:** What are the resource, network, and migration trade-offs of integrated scheduling?
- **RQ7:** How does scheduling performance change with increasing application and infrastructure scale?
- **RQ8:** How robust is PRISM-SFC under node failures, link failures, bursty workloads, and resource pressure?

## 5. Related Work and Literature Review
PRISM-SFC builds on established literature in DAG microservice scheduling, network-aware Kubernetes scheduling, SFC placement, and cooperative MARL (CTDE MAPPO). Individual techniques (XGBoost, MAPPO, OR-Tools CP-SAT) are established methods; no novelty is claimed for them individually.

## 6. Research Gap and Qualified Contributions
The contribution of PRISM-SFC is the **integrated, simulation-first orchestration framework and its empirical evaluation** combining DAG-derived microservice chains, causal forecasting, `B1`–`B5` + `MAPPO`/`CentralizedPPO` scheduling, external CP-SAT bounded repair, transactional migration, and a monitoring/Kubernetes adapter.

## 7. System Requirements and Assumptions
- **Single-cluster edge scope:** 5 heterogeneous edge worker nodes (`edge-node-01`..`edge-node-05`).
- **Application scope:** E-commerce + Digital Payment Ecosystem only.
- **SFC definition:** Ordered application microservice chains derived from the DAG (not NFV middleboxes).
- **Simulation-first:** SimPy + Gymnasium; live Kubernetes cluster validation remains outstanding.

## 8. Application DAG and SFC Formulation
The nine microservices (`api-gateway`, `authentication`, `product-catalogue`, `shopping-cart`, `order-management`, `inventory`, `payment-processing`, `fraud-detection`, `notification`) form a validated DAG. Synchronous workflows use parallel branch synchronization ($\max$ over parallel branches), while `notification` is detached asynchronously and excluded from synchronous critical-path SLOs.

```mermaid
flowchart LR
    GW["api-gateway"] --> AUTH["authentication"]
    GW --> CAT["product-catalogue"]
    GW --> CART["shopping-cart"]
    CART --> ORD["order-management"]
    ORD --> INV["inventory"]
    ORD --> PAY["payment-processing"]
    PAY --> FRAUD["fraud-detection"]
    PAY -. async .-> NOTIF["notification"]
```

## 9. Mathematical and Network Model
- **Bandwidth accounting:** $B_{\text{used}, l} = \min(B_{\text{offered}, l}, B_{\text{capacity}, l})$, $B_{\text{available}, l} = \max(0, B_{\text{capacity}, l} - B_{\text{offered}, l})$, $\rho_l = B_{\text{used}, l} / B_{\text{capacity}, l}$.
- **Candidate feasibility:** $B_{\text{existing}, l} + B_{\text{candidate}, l} \le B_{\text{capacity}, l}$.
- **Queueing delay:** Measured directly from SimPy queue/service events in milliseconds.

## 10. Infrastructure and Heterogeneous Edge-Node Model
Five heterogeneous edge nodes (`4–16 vCPU`, `4096–65536 MiB`, speed factors `0.8–1.8`) connected by 5 links (`200–1000 Mbps`, `4–12 ms` base latency).

## 11. System Architecture and Component Descriptions
```mermaid
flowchart TD
    SIM["SimPy Simulation & ClusterManager"] --> FC["Forecasting (XGBoost / Persistence)"]
    SIM --> SCHED["Schedulers (B1-B5, MAPPO, CentralizedPPO)"]
    FC --> SCHED
    SCHED --> VAL["Global Feasibility Validator & CP-SAT Repair"]
    VAL --> ORCH["IntegratedOrchestrator & TransactionalMigrationManager"]
    ORCH --> API["FastAPI + WebSocket + React Dashboard"]
    ORCH -. opt-in .-> K8S["KubernetesAdapter (Dry-Run / Controlled Patch)"]
```

## 12. Forecasting Methodology
Causal lag (`3`) and rolling (`5`) features predict future link latency (ms) and available bandwidth (Mbps) at `horizon_steps=5` with chronological train/val/test splits. Model selection uses validation MAE/RMSE; persistence is retained whenever it outperforms XGBoost.

## 13. B1–B5 Scheduling Heuristics
- `B1_FirstFit`: Lexicographic first eligible node.
- `B2_BestFit`: Minimal normalized residual CPU/memory fit.
- `B3_NetworkAwareGreedy`: Minimizes incremental inter-node latency.
- `B4_ChainAwareGreedy`: Minimizes weighted complete-chain latency across all workflows.
- `B5_PredictiveNetworkAware`: `B4` using validation-selected forecasts with stale fallback.

## 14. MAPPO and Centralized PPO Methodology
- **MAPPO:** 9 microservice agents with parameter-shared `SharedActor` (`nn.Embedding(9, 16)`), node-level action masks, and `CentralizedCritic` $V(s_{\text{global}})$.
- **Centralized PPO:** Single `CentralizedPolicy` mapping $s_{\text{global}}$ to $9 \times 5$ masked categorical heads + $V(s_{\text{global}})$.
- **Repair-aware PG treatment:** Transitions altered by CP-SAT repair (`REPAIRED_FEASIBLE`) or `REJECTED` are masked out of the actor policy-gradient loss (`pg_mask = 0.0`).

## 15. CP-SAT Feasibility Validation and Repair
OR-Tools CP-SAT (`scale_factor=1000`, `timeout_s=2.0`) minimizes Hamming distance $0.5 \sum |x_{\text{new}} - x_{\text{cand}}|$ with deterministic tie-breaking and explicit 5-status handling (`OPTIMAL`, `FEASIBLE`, `INFEASIBLE`, `UNKNOWN`, `MODEL_INVALID`). Every repaired placement is independently revalidated via `validate_global_feasibility()`.

## 16. Migration and Rescheduling Methodology
`ReschedulingController` enforces `cooldown_s=10.0` and no-op suppression. `TransactionalMigrationManager` uses `threading.RLock()`, optimistic `expected_version` checks, make-before-break validation (bypassing hysteresis during failure recovery), and atomic rollback.

## 17. Monitoring Dashboard and Kubernetes Adapter
- **Monitoring:** FastAPI (`/api/*`, `WS /ws/telemetry`) + 7-tab React TypeScript dashboard (`frontend/`).
- **Kubernetes Adapter:** Opt-in (`PRISM_EXECUTION_MODE=kubernetes`), least-privilege RBAC (`deployment/kubernetes/`), minimal `nodeSelector` patches with `resourceVersion` concurrency and Pod readiness verification.

## 18. Experimental Setup, Configurations, Seeds, and Metrics
- **5-seed suite (`experiments/phase_6_10/configs/experiment_suite.yaml`):** `seeds=[42, 43, 44, 45, 46]`, `eval_seed_offset=1000`, `rl_train_episodes=15`, `rl_eval_episodes=5`, `rl_max_steps=8`.

## 19. Experimental Results (Traceable to `experiments/phase_6_10/raw/`)
### Baseline & RL Comparison (5 Seeds: 42–46)
| Method | Mean Latency (ms) | Std (ms) | Mean Reward | Pre-Repair Feas. | Repair Rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Random (masked) | 57.39 | 1.56 | 2.27 | 0.835 | 0.155 |
| B1_FirstFit | 39.28 | 0.00 | 4.48 | 1.000 | 0.000 |
| B2_BestFit | 62.91 | 0.20 | 2.73 | 1.000 | 0.000 |
| B3_NetworkAware | 39.28 | 0.00 | 4.48 | 1.000 | 0.000 |
| B4_ChainAware | 17.96 | 0.00 | 6.81 | 1.000 | 0.000 |
| B5_Predictive | 17.96 | 0.00 | 6.81 | 1.000 | 0.000 |
| MAPPO_det | 39.19 | 17.11 | 4.95 | 0.880 | 0.120 |
| CentralizedPPO_det | 54.38 | 8.65 | 4.13 | 0.800 | 0.200 |

### Scalability (`scalability.json`)
- `5 nodes`: `admitted=True`, candidate gen `3.04 ms`, validation `0.13 ms`
- `10 nodes`: `admitted=True`, candidate gen `8.07 ms`, validation `0.13 ms`
- `20 nodes`: `admitted=True`, candidate gen `24.82 ms`, validation `0.17 ms`

## 20. Statistical Analysis and Interpretation
Paired comparisons (`n=5`, $t_{0.975, df=4} = 2.776$):
- `MAPPO_det` vs. `B4` latency diff: `+21.23 ms` (`95% CI [-0.01, +42.47] ms`).
- `MAPPO_det` vs. `CentralizedPPO_det` latency diff: `-15.19 ms` (`95% CI [-41.92, +11.54] ms`).
Confidence intervals cross zero; findings are descriptive.

## 21. Research Question-by-Question Answers
| RQ | Status | Raw Evidence | Key Finding |
| --- | --- | --- | --- |
| RQ1 | Supported | `baseline_comparison.json`, `per_workflow_results.json` | `B4` (`17.96 ms`) < `B1` (`39.28 ms`) & `B2` (`62.91 ms`) |
| RQ2 | Supported | `baseline_comparison.json`, `workload_sweep.json` | `B4`/`B5` best; `B2` highest latency |
| RQ3 | Inconclusive (Rejected at 15 ep) | `baseline_comparison.json` | `MAPPO_det` (`39.19 ms`) & `CentralizedPPO_det` (`54.38 ms`) > `B4` (`17.96 ms`) |
| RQ4 | Inconclusive | `forecasting_eval.json`, `forecasting_scheduling_ablation.json` | Persistence (`0.0` MAE) beat XGBoost |
| RQ5 | Supported | `baseline_comparison.json`, `ablation_results.json` | Repair elevated RL feasibility to `100%` |
| RQ6 | Supported | `migration_results.json` | Cooldown, no-op, and rollback verified |
| RQ7 | Supported | `scalability.json` | Validation `0.13–0.17 ms` up to 20 nodes |
| RQ8 | Partially supported | `robustness_results.json` | Node failure & infeasible fallback verified; link-failure/timeout not in dedicated JSON |

## 22. Discussion and Implications
Chain-aware greedy (`B4`) is highly effective on the 5-node e-commerce topology. External CP-SAT repair guarantees hard-constraint safety for RL schedulers.

## 23. Limitations and Threats to Validity
1. Small RL training budget (`15` episodes) and `n=5` seeds.
2. Live Kubernetes cluster execution not performed.
3. No transparent live stateful container migration.

## 24. Conclusion and Future Work
PRISM-SFC delivers a complete, reproducible, simulation-first orchestration framework. Future work includes large-scale multi-hundred-episode RL training and live KIND cluster validation.

## 25. References
See `research/references/references.bib` for all verified Phase 1 BibTeX entries.
