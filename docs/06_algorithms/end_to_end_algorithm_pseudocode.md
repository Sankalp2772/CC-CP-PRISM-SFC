# End-to-End Algorithm Pseudocode (Phase 5.6)

## 1. Initial Placement
```text
INPUT: app_dag, infra_state, telemetry_history, scheduler
chains <- derive_chains(validate_dag(app_dag))
forecast <- xgboost_forecast(telemetry_history) // fallback if stale
obs, mask <- build_observation(infra_state, forecast, chains)
cand <- scheduler.propose(obs, mask)
feas <- ortools_validate_and_repair(cand, infra_state, forecast, chains)
IF NOT feas.admitted: RETURN REJECTED(feas.reason)
RETURN commit_transaction(feas.placement, infra_state.version)
```

## 2. Dynamic Rescheduling & Migration Transaction
```text
INPUT: trigger, x_prev, infra_state, telemetry_history, scheduler
IF trigger.non_critical AND telemetry_stale(telemetry_history): RETURN NO_OP
forecast <- xgboost_forecast(telemetry_history)
obs, mask <- build_observation(infra_state, forecast, active_chains)
cand <- scheduler.propose(obs, mask)
feas <- ortools_validate_and_repair(cand, infra_state, forecast, active_chains)
IF NOT feas.admitted: RETURN PRESERVE(x_prev)
IF NOT migration_net_beneficial(x_prev, feas.placement, delta_hyst) AND NOT trigger.hard_failure:
    RETURN PRESERVE(x_prev)
tx <- prepare_make_before_break(x_prev, feas.placement, infra_state)
IF NOT tx.ready: RETURN rollback(tx, x_prev)
RETURN commit_and_release_old(tx)
```
