# Initial Placement Workflow (Phase 4.3)

1. **Receive Request:** Workload Generator emits `ApplicationDAGSpec` / request arrival.
2. **Load DAG:** DAG Manager validates acyclicity (`FR-01`). *Failure:* reject `INVALID_DAG`.
3. **Derive Chains:** Chain Generator extracts ordered `MicroserviceChain`s (`FR-02`). *Failure:* reject `INVALID_CHAIN`.
4. **Read Infra State:** Infrastructure Manager provides immutable `InfrastructureState` snapshot (`FR-03`).
5. **Obtain Telemetry:** Telemetry Aggregator provides normalized metrics and `stale_l` flags (`FR-04`).
6. **Obtain Forecasts:** XGBoost Predictor outputs `NetworkForecast` (or conservative fallback if stale) (`FR-05`).
7. **Construct Observation:** State Aggregator builds `SchedulerObservation` + `ActionMask`.
8. **Generate Candidate:** Scheduler (`MAPPO` or baseline) proposes `CandidatePlacement` (`FR-06`, `FR-10`).
9. **Apply Action Masking:** Invalid nodes are masked prior to selection.
10. **Validate Hard Constraints:** OR-Tools checks node CPU/memory, availability, and link bandwidth (`FR-07`).
11. **Evaluate Complete-Chain SLO:** Checks $L_{C_w}(t) + \delta_w \le D_w^{\text{SLO}}$ (`FR-08`).
12. **Bounded Repair (If Needed):** If Step 10 or 11 fails, OR-Tools attempts bounded repair.
13. **Admit or Reject:** If feasible, `ADMISSION_ACCEPTED`; otherwise `ADMISSION_REJECTED` (`FR-09`), preserving running state.
14. **Commit Placement State:** Orchestration Manager updates `PodPlacementState` and link bandwidths (`FR-12`).
15. **Start Execution:** `SimPy` executes pod processing and chain communication.
16. **Collect Metrics:** Evaluation Engine records all 16 metrics (`FR-13`, `FR-14`).
