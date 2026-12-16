# MAPPO Execution Feedback Integration (Phase 5.6)

- **Trajectory Tuple:** `(obs, global_state, raw_action, action_mask, feasible, repaired, admitted, realized_latency, slo_violated, migration_cost, reward)`.
- **Rejected Candidates:** Never committed; logged with `admitted=False` and receive a bounded rejection feedback signal so the policy learns to avoid infeasible regions.
- **Repaired Actions:** Treated honestly—`repaired=True` is flagged in `info`, and the policy receives the realized post-repair outcome minus a bounded repair-penalty signal (without teaching the policy that the un-repaired infeasible action was valid).
- **Hard Constraints:** Remain strictly enforced outside the reward by `ActionMask` + `OR-Tools`.
