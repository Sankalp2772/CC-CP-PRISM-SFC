# PRISM-SFC Phase 6.10 — Experimental Results

## 1. Baseline & RL Comparison (5 Seeds: 42–46)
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

## 2. Scalability (5, 10, 20 Nodes)
- `5 nodes`: `admitted=True`, `candidate_gen_time_ms=3.04 ms`, `validation_time_ms=0.13 ms`
- `10 nodes`: `admitted=True`, `candidate_gen_time_ms=8.07 ms`, `validation_time_ms=0.13 ms`
- `20 nodes`: `admitted=True`, `candidate_gen_time_ms=24.82 ms`, `validation_time_ms=0.17 ms`
