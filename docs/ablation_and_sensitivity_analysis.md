# PRISM-SFC Phase 6.10 — Ablation & Sensitivity Analysis

1. **Resource-only (`B1`/`B2`) vs. Chain-aware (`B4`)**: `B4` reduces mean workflow latency from `39.28 ms` (`B1`) and `62.91 ms` (`B2`) to `17.96 ms` by optimizing complete-chain critical-path latency.
2. **Global Validation + CP-SAT Repair**: Elevates `MAPPO_det` final feasibility from `88.0%` pre-repair to `100%` admitted, and `CentralizedPPO_det` from `80.0%` pre-repair to `100%` admitted.
3. **9-Agent MAPPO vs. Centralized PPO**: `MAPPO_det` achieved lower mean latency (`39.19 ms` vs. `54.38 ms`) and higher mean reward (`4.95` vs. `4.13`) than `CentralizedPPO_det` under the 15-episode budget, though `B4` remains strongest overall.
