# PRISM-SFC Phase 6.6 — RL Comparative Evaluation

**Configuration:** `configs/centralized_ppo.yaml` (`train_seeds=[42, 43]`, `train_episodes=15`, `eval_episodes=5`, `max_steps=8`, `eval_seed=seed+1000`).
**Raw Results:** `experiments/phase_6_6/results.json`.

## Summary Across Seeds (`42`, `43`)
| Method | Mean Reward (42 / 43) | Pre-Repair Feas. (42 / 43) | Final Feas. (42 / 43) | Repair Rate (42 / 43) | Mean Latency ms (42 / 43) | P95 Latency ms (42 / 43) |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| Random (masked) | 2.22 / 2.23 | 0.80 / 0.90 | 1.00 / 0.95 | 0.20 / 0.05 | 55.85 / 58.96 | 75.97 / 80.59 |
| B4 Chain-Aware | 6.81 / 6.81 | 1.00 / 1.00 | 1.00 / 1.00 | 0.00 / 0.00 | 17.96 / 17.96 | 17.96 / 17.96 |
| MAPPO (det) | 6.47 / 3.17 | 1.00 / 1.00 | 1.00 / 1.00 | 0.00 / 0.00 | 23.70 / 62.04 | 23.70 / 62.04 |
| MAPPO (stoch) | 2.49 / 2.36 | 0.83 / 0.85 | 0.98 / 0.98 | 0.15 / 0.13 | 57.29 / 56.38 | 74.90 / 70.53 |
| CentralizedPPO (det) | 4.59 / 3.45 | 1.00 / 0.00 | 1.00 / 1.00 | 0.00 / 1.00 | 48.72 / 53.59 | 48.72 / 53.59 |
| CentralizedPPO (stoch) | 2.49 / 2.26 | 0.88 / 0.75 | 1.00 / 1.00 | 0.13 / 0.25 | 54.59 / 56.26 | 66.99 / 72.05 |

## Key Findings
- `B4` remains the strongest baseline (`6.81` reward, `17.96 ms` latency, `0%` repair).
- `MAPPO_det` achieved `100%` pre-repair feasibility on both seeds after 15 training episodes, whereas `CentralizedPPO_det` collapsed to an infeasible joint action on seed `43` (`100%` repair).
- OR-Tools CP-SAT repair remains essential as an external hard-constraint gate for both RL methods.
