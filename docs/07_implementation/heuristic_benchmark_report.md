# PRISM-SFC Phase 6.3 — Heuristic Benchmark Report

**Configuration:** `configs/default_scenario.yaml` (5 heterogeneous edge nodes, 9 e-commerce microservices, seed 42).
**Harness:** `src/schedulers/benchmark.py` (`run_scheduler_benchmark`).

## Measured Results

### Stationary (`25.0 rps`)
| Scheduler | Decision Time (ms) | Locally Feasible | Mean CPU Util | Mean Mem Util | CPU Std | Predicted Chain Latency (ms) | Changed Assignments |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: |
| B1_FirstFit | 0.4711 | True | 0.3125 | 0.1031 | 0.4070 | 32.2333 | 9 |
| B2_BestFit | 0.2091 | True | 0.4000 | 0.2000 | 0.4430 | 52.7750 | 9 |
| B3_NetworkAwareGreedy | 1.2000 | True | 0.3125 | 0.1031 | 0.4070 | 32.2333 | 9 |
| B4_ChainAwareGreedy | 1.5321 | True | 0.1250 | 0.0234 | 0.1936 | 14.6111 | 9 |
| B5_PredictiveNetworkAware | 1.5600 | True | 0.1250 | 0.0234 | 0.1936 | 14.6111 | 9 |

### Variable (`55.0 rps`)
| Scheduler | Decision Time (ms) | Locally Feasible | Mean CPU Util | Mean Mem Util | CPU Std | Predicted Chain Latency (ms) | Changed Assignments |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: |
| B1_FirstFit | 0.2095 | True | 0.3125 | 0.1031 | 0.4070 | 32.2333 | 9 |
| B2_BestFit | 0.2202 | True | 0.4000 | 0.2000 | 0.4430 | 52.7750 | 9 |
| B3_NetworkAwareGreedy | 0.6532 | True | 0.3125 | 0.1031 | 0.4070 | 32.2333 | 9 |
| B4_ChainAwareGreedy | 2.2232 | True | 0.1250 | 0.0234 | 0.1936 | 14.6111 | 9 |
| B5_PredictiveNetworkAware | 1.4866 | True | 0.1250 | 0.0234 | 0.1936 | 14.6111 | 9 |

### Bursty (`90.0 rps`)
| Scheduler | Decision Time (ms) | Locally Feasible | Mean CPU Util | Mean Mem Util | CPU Std | Predicted Chain Latency (ms) | Changed Assignments |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: |
| B1_FirstFit | 0.2032 | True | 0.3125 | 0.1031 | 0.4070 | 32.2333 | 9 |
| B2_BestFit | 0.2074 | True | 0.4000 | 0.2000 | 0.4430 | 52.7750 | 9 |
| B3_NetworkAwareGreedy | 0.6651 | True | 0.3125 | 0.1031 | 0.4070 | 32.2333 | 9 |
| B4_ChainAwareGreedy | 1.7861 | True | 0.1250 | 0.0234 | 0.1936 | 14.6111 | 9 |
| B5_PredictiveNetworkAware | 2.0393 | True | 0.1250 | 0.0234 | 0.1936 | 14.6111 | 9 |
