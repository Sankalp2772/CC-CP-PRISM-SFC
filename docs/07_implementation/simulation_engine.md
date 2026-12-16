# Simulation Engine (Phase 6.1)

- **Network Simulation (`simulation/network/network_simulator.py`):** Aggregates offered traffic without double-counting, computes residual bandwidth & utilization $\rho_l$, simulates per-link `SimPy` queueing delay $\kappa_l = d_l^{\text{queue}}(t)$ (`ms`), and supports link failure/recovery.
- **Execution Engine (`simulation/environment/sim_engine.py`):** Simulates Poisson arrivals, per-service `SimPy` queues, sequential stages, parallel branch synchronization (`simpy.AllOf`), conditional edges, detached async `Notification`, and deterministic seeded runs.
