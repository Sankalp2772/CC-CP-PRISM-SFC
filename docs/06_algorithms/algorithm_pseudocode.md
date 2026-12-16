# Language-Independent Algorithm Pseudocode (Phase 5.4)

## 1. XGBoost Prediction Pipeline
```text
INPUT: telemetry_history, link_id, horizon_s, staleness_threshold
IF age(telemetry_history[link_id]) > staleness_threshold OR missing:
    RETURN NetworkForecast(fallback_latency, fallback_bw, fallback_used=TRUE)
features <- extract_causal_lag_and_rolling_features(telemetry_history, link_id)
pred_lat <- xgboost_lat_model.predict(features)
pred_bw  <- xgboost_bw_model.predict(features)
RETURN NetworkForecast(pred_lat, pred_bw, fallback_used=FALSE)
```

## 2. Heuristic Baselines (B1–B5)
```text
INPUT: observation, action_mask, mode IN {FirstFit, BestFit, NetGreedy, ChainGreedy, PredHeuristic}
order <- hybrid_topological_critical_path_order(DAG)
FOR ms IN order:
    eligible <- {n IN N : action_mask[ms, n] == 1}
    IF eligible is EMPTY: RETURN CandidatePlacement(INFEASIBLE)
    placement[ms] <- argmin_{n IN eligible} score(ms, n, mode, observation)
RETURN CandidatePlacement(placement)
```

## 3. MAPPO Decision Cycle
```text
INPUT: per_agent_obs[1..|V|], action_mask[1..|V|]
FOR each microservice agent i IN V:
    logits_i <- actor_network(per_agent_obs[i])
    masked_logits_i <- apply_mask(logits_i, action_mask[i])
    node_i <- sample_or_argmax(softmax(masked_logits_i))
RETURN CandidatePlacement({i: node_i})
```

## 4. Hybrid Feasibility Validation & Bounded Repair
```text
INPUT: candidate, infra_state, forecast, repair_timeout
IF check_hard_constraints(candidate) AND check_chain_slos(candidate, forecast):
    RETURN FeasibilityResult(ADMITTED, repaired=FALSE, candidate)
repaired <- ortools_bounded_repair(candidate, infra_state, forecast, timeout=repair_timeout)
IF repaired.status IN {OPTIMAL, FEASIBLE}:
    RETURN FeasibilityResult(ADMITTED, repaired=TRUE, repaired.placement)
RETURN FeasibilityResult(REJECTED, reason="INFEASIBLE_OR_TIMEOUT")
```
