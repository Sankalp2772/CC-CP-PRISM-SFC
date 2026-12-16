# Heuristic Baseline Design (Phase 5.2)

**Phase:** Phase 5.2 — Network-Aware Heuristic Scheduling Baselines

All baselines implement `scheduler_interface_specification.md`, consume identical `SchedulerObservation` + `ActionMask`, and pass through `OR-Tools` feasibility validation.

## 1. Five Core Baselines & Limitations

| Baseline | Placement Rule | Complexity | Complete-Chain? | Forecasts? | Migration Cost? | Key Limitation |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **B1: Resource-Aware First Fit** | First eligible node with CPU/mem | $O(|V||N|)$ | No | No | No | Network-blind; high inter-node latency. |
| **B2: Best Fit** | Minimizes remaining CPU/mem waste | $O(|V||N|)$ | No | No | No | Packs pods tightly without link awareness. |
| **B3: Network-Aware Greedy** | Minimizes comm cost to already-placed neighbors | $O(|V||N||E|)$ | No | No | No | Local greedy; ignores downstream chain hops. |
| **B4: Chain-Aware Greedy** | Evaluates complete-chain latency $L_{C_w}$ | $O(|V||N| \cdot |W|)$ | Yes | No | Optional | Reactive only; no proactive congestion avoidance. |
| **B5: Predictive Network-Aware** | B4 using `XGBoost` forecasts $(\tilde{d}_l, \tilde{B}_l^{\text{avail}})$ | $O(|V||N| \cdot |W|)$ | Yes | Yes | Optional | Heuristic; cannot learn complex multi-workflow trade-offs. |

## 2. Microservice Ordering Strategy
- **Recommended Hybrid Ordering:** Order microservices by **Critical-Path Priority** (highest-SLO-sensitivity workflow first) broken by **DAG Topological Order** and **Highest Communication Degree** for shared services (`GW`, `AUTH`, `ORD`).
