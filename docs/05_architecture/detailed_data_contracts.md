# Detailed Conceptual Data Contracts (Phase 4.2)

**Note:** Language-neutral conceptual schemas; actual measurements are strictly separated from forecasted values, with timestamps and version IDs for staleness detection.

| # | Data Structure | Owner | Key Fields, Types & Units | Validation Rules |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **Application DAG** | DAG Manager | `app_id` (str), `version` (int), `vertices` (list), `edges` (list), `deadline_ms` (float, ms) | Acyclic; non-empty; `deadline_ms > 0`. |
| 2 | **Microservice Definition** | DAG Manager | `ms_id` (str), `cpu_demand` (float, vCPU), `mem_demand` (int, MB), `base_proc_ms` (float, ms), `stateless` (bool) | Demands $> 0$; `ms_id` unique. |
| 3 | **Workflow Definition** | DAG Manager | `workflow_id` (str), `selection_prob` (float, ratio), `edge_probs` (map), `slo_ms` (float, ms) | $\sum p_w = 1$; $\pi_{i,j}^w \in [0,1]$. |
| 4 | **Microservice Chain** | DAG Manager | `chain_id` (str), `workflow_id` (str), `ordered_ms` (list), `parallel_groups` (list), `slo_ms` (float, ms) | Valid path in DAG; `slo_ms > 0`. |
| 5 | **Request Context** | Workload Gen | `req_id` (str), `workflow_id` (str), `arrival_ts` (float, s), `payload_mb` (float, Mb), `status` (enum) | `arrival_ts >= 0`; `payload_mb > 0`. |
| 6 | **Workload State** | Workload Gen | `timestamp` (float, s), `arrival_rate` (float, req/s), `active_requests` (int), `edge_rates` (map, req/s) | Non-negative rates and counts. |
| 7 | **Edge-Node State** | Infra Manager | `node_id` (str), `cpu_cap` (vCPU), `mem_cap` (MB), `cpu_avail` (vCPU), `mem_avail` (MB), `speed_factor` (float), `available` (bool), `version` (int) | `0 <= avail <= cap`; `speed_factor > 0`. |
| 8 | **Pod Placement State** | Infra Manager | `timestamp` (float), `version` (int), `current_map` (ms->node), `prev_map` (ms->node) | Every active pod mapped to 1 node. |
| 9 | **Network Topology State** | Infra Manager | `link_id` (str), `src_node`, `dst_node`, `base_lat_ms` (ms), `bw_cap_mbps` (Mbps), `bw_avail_mbps` (Mbps), `available` (bool) | `0 <= bw_avail <= bw_cap`. |
| 10 | **Network Telemetry Record** | Telemetry Mgr | `timestamp` (float), `link_id` (str), `observed_rtt_ms` (ms), `observed_bw_mbps` (Mbps), `congestion` (ratio), `stale` (bool) | Finite values; `stale` set on timeout. |
| 11 | **Network Forecast** | XGBoost Pred | `forecast_ts` (float), `horizon_s` (float), `link_id` (str), `pred_lat_ms` (ms), `pred_bw_mbps` (Mbps), `fallback_used` (bool) | Finite; clearly tagged as predicted. |
| 12 | **Scheduler Observation** | State Aggregator | `obs_ts` (float), `state_version` (int), `node_states`, `link_states`, `forecasts`, `chain_demands`, `action_mask` | Normalized; no NaN/Inf. |
| 13 | **Candidate Placement** | Scheduler | `candidate_map` (ms->node), `policy_id` (str), `decision_time_ms` (float, ms) | Matches `ms_id` and `node_id` sets. |
| 14 | **Feasibility Result** | OR-Tools Engine | `feasible` (bool), `repaired` (bool), `admission_decision` (ADMITTED/REJECTED), `reason` (str), `validated_map` | `reason` non-empty if `REJECTED`. |
| 15 | **Placement Decision** | Orchestration Mgr | `decision_id` (str), `timestamp` (float), `final_map` (ms->node), `bw_allocations` (map, Mbps), `slo_feasible` (bool) | Passed `FeasibilityResult`. |
| 16 | **Migration Request** | Migration Mgr | `mig_id` (str), `ms_id`, `src_node`, `dst_node`, `est_overhead_ms` (ms), `mig_bw_mbps` (Mbps), `approved` (bool) | `src_node != dst_node`; headroom verified. |
| 17 | **Migration Result** | SimPy / K8s | `mig_id` (str), `success` (bool), `actual_duration_ms` (ms), `rolled_back` (bool) | `rolled_back=true` on failure. |
| 18 | **Experiment Metric Record** | Eval Engine | `run_id` (str), `seed` (int), `window_ts` (float), `metrics` (16-metric dict from `metric_dictionary.md`) | All 16 metrics finite & traceable. |
