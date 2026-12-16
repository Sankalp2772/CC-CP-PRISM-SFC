# Simulation Validation Strategy (Phase 4.4)

| Test Level | Validation Targets (Conceptual) |
| :--- | :--- |
| **Unit Tests** | CPU/memory accounting, link bandwidth aggregation, $d_{i,j}^{\text{comm}}$ calculation (0 if $u=v$), DAG acyclicity, parallel $\max$ sync, migration indicator $m_i(t)$. |
| **Integration Tests** | `SimPy` + `Gymnasium` `step()`/`reset()` cycle, `OR-Tools` validation/repair gate, stale telemetry fallback, make-before-break migration rollback. |
| **System Tests** | Bit-identical reproducibility under fixed `(seed_workload, seed_network, seed_algo)`, 16-metric completeness, and zero hard-constraint violations across stress scenarios. |
