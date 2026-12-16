# Algorithm Comparison and Ablation Design (Phase 5.4)

## 1. Fair Benchmark Suite (8 Approaches)
1. **Resource-Aware First Fit** (`B1`)
2. **Best Fit** (`B2`)
3. **Network-Aware Greedy** (`B3`)
4. **Chain-Aware Greedy** (`B4`)
5. **Predictive Network-Aware Heuristic** (`B5`)
6. **Centralized RL (Single-Agent PPO)**
7. **Cooperative MAPPO (Primary RL Candidate)**
8. **Exact / Bounded OR-Tools MILP** (on manageable small/medium instances)

All 8 approaches run on identical `SimPy` topologies, E-commerce DAGs, workload/network seeds, telemetry histories, and SLO thresholds, and pass through the same `OR-Tools` feasibility validation gate. None receive future information unavailable to others. **OR-Tools MILP Limitation:** Due to exponential worst-case runtime, exact/bounded `OR-Tools` MILP is evaluated only on manageable small-to-medium instances to quantify optimality gaps.

## 2. Ablation Studies
1. **Network Forecasting:** `XGBoost Forecast` vs. `Current Observed State` (isolates proactive prediction value).
2. **Chain-Aware Placement:** `Complete-Chain Objective` vs. `Individual-Service Placement` (isolates chain-level optimization).
3. **Multi-Agent vs. Centralized:** `MAPPO` vs. `Centralized PPO` (isolates CTDE coordination value).
4. **Migration-Aware Rescheduling:** `Hysteresis + Migration Cost` vs. `Migration-Unaware` (isolates stability/thrashing control).
5. **Hybrid Feasibility:** `Masking + OR-Tools Repair` vs. `Masking Only` (isolates hard-constraint & SLO guarantee).
