# PRISM-SFC Phase 6.3 — Heuristic Scheduler Implementation

**Status:** `PHASE 6.3 — HEURISTIC SCHEDULERS IMPLEMENTED AND VALIDATED, AWAITING HUMAN REVIEW`

## 1. Implemented Schedulers (`src/schedulers/heuristics.py`)
All five approved heuristic schedulers implement `BaseScheduler`:

1. **`B1_FirstFit` (`FirstFitScheduler`)**: Places each microservice on the first eligible node in deterministic lexicographic `node_id` order that satisfies CPU and memory constraints.
2. **`B2_BestFit` (`BestFitScheduler`)**: Selects the eligible node with minimal normalized residual CPU and memory capacity to reduce fragmentation, with deterministic `node_id` tie-breaking.
3. **`B3_NetworkAwareGreedy` (`NetworkAwareGreedyScheduler`)**: Orders microservices by descending total edge communication rate and places each on the eligible node minimizing incremental inter-node latency to already-placed neighbors.
4. **`B4_ChainAwareGreedy` (`ChainAwareGreedyScheduler`)**: Evaluates complete-chain weighted latency across all e-commerce workflows (`estimate_chain_latency_ms`), accounting for parallel branch synchronization (`max`) and detached asynchronous `notification`.
5. **`B5_PredictiveNetworkAware` (`PredictiveNetworkAwareScheduler`)**: Extends `B4` by using `NetworkForecastResult` (`predicted_latency_ms`, `predicted_available_bandwidth_mbps`) when `status == "VALID"`, falling back to current telemetry / base link latency when forecasts are `STALE_FALLBACK`, `MISSING_FALLBACK`, or `ERROR_FALLBACK`.

## 2. Configuration (`configs/schedulers.yaml`)
- `seed: 42`
- `tie_breaking: lexicographic_node_id`
- Benchmark scenarios: `stationary_25rps` (25.0 rps), `variable_55rps` (55.0 rps), `bursty_90rps` (90.0 rps).
