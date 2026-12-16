# PRISM-SFC Workload Model

**Phase:** Phase 3.1 — System Model Definition  
**Note:** All parameters below are symbolic/illustrative, not measured production traces.

---

## 1. Workload Parameters

- **Incoming Request Rate ($\lambda(t)$):** Time-varying arrival rate of external E-commerce requests (requests/sec).
- **Request Types & Workflow Selection Probabilities ($p_w$):** Each arriving request selects a workflow $w \in \{\text{Product Browsing}, \text{Order Placement}, \text{Payment Processing}\}$ with probability $p_w$ ($\sum_w p_w = 1$).
- **Microservice Invocation Rates ($\lambda_m(t)$):** Derived from $\lambda(t)$ and $p_w$ across all workflows that include microservice $m$ (shared services such as `API Gateway` and `Authentication` experience aggregate invocation rates).
- **Concurrent Requests:** Multiple requests execute concurrently across the cluster, sharing node CPU/memory and inter-node link bandwidth.
- **Workload Bursts & Changing Demand:** $\lambda(t)$ and workflow mix $p_w(t)$ vary over time (e.g., diurnal cycles and flash-sale bursts).

---

## 2. Impact on System Resources

- **CPU & Memory Demand:** Higher $\lambda_m(t)$ increases pod CPU utilization and memory pressure; insufficient compute causes pod-level queuing delays.
- **Network Demand:** Higher traffic rates along inter-node edges consume available link bandwidth $B_e^{\text{avail}}$, increasing $\rho_e$ and link congestion $\kappa_e$, which in turn degrades inter-microservice communication latency.
