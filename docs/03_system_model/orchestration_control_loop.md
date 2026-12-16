# PRISM-SFC Orchestration Control Loop

**Phase:** Phase 3.1 — System Model Definition  
**Note:** `MAPPO` (proposed RL scheduler) and `OR-Tools` (proposed feasibility/constraint validator) are referenced strictly as future algorithmic components; agent design and optimization equations are deferred to Phase 3.2+.

---

## 1. Conceptual 10-Step Control Loop

```mermaid
flowchart TD
    S1["1. Collect Telemetry"] --> S2["2. Update System State"]
    S2 --> S3["3. Forecast Network Conditions (XGBoost, proposed)"]
    S3 --> S4["4. Identify Scheduling / Rescheduling Opportunities"]
    S4 --> S5["5. Generate Candidate Placements (MAPPO, proposed if justified)"]
    S5 --> S6["6. Evaluate Complete-Chain Latency & SLO Feasibility"]
    S6 --> S7["7. Validate Resource & Network Constraints (OR-Tools, proposed)"]
    S7 --> S8["8. Apply Eligible Placement Decision"]
    S8 --> S9["9. Monitor Resulting System"]
    S9 --> S10["10. Repeat When Conditions Change"]
    S10 --> S1
```

1. **Collect Telemetry:** Gather node, pod, link, and trace metrics (`Prometheus` / `OpenTelemetry` aligned).
2. **Update System State:** Synchronize available CPU/memory, link bandwidths, and active pod placements.
3. **Forecast Network Conditions:** Predict short-horizon inter-node latency and available bandwidth.
4. **Identify Opportunities:** Detect new DAG/chain arrivals, predicted link degradation, or SLO risks.
5. **Generate Candidate Placements:** Propose pod-to-edge-node mappings across complete microservice chains.
6. **Evaluate SLO Feasibility:** Estimate end-to-end chain latency and verify application/chain SLOs.
7. **Validate Constraints:** Verify node CPU/memory and link bandwidth limits are not exceeded.
8. **Apply Decision:** Bind new pods or execute net-beneficial migrations; reject infeasible arrivals safely.
9. **Monitor Resulting System:** Track all 16 evaluation metrics.
10. **Repeat:** Trigger next cycle on periodic interval or condition change.
