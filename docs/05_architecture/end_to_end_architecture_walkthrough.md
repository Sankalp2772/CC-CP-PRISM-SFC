# End-to-End Architecture Walkthrough (Phase 4.5)

- **Scenario A (Initial Deployment):** E-commerce DAG ingested $\rightarrow$ chains derived $\rightarrow$ `XGBoost` forecasts $\rightarrow$ `MAPPO` proposes masked placement $\rightarrow$ `OR-Tools` validates Priority 1 & 2 $\rightarrow$ `ADMITTED` $\rightarrow$ `SimPy` executes & logs 16 metrics.
- **Scenario B (Network Congestion):** Link $\rho_l \to 1$ $\rightarrow$ `Telemetry Aggregator` alerts $\rightarrow$ `Migration Mgr` checks net-benefit $> c^{\text{mig}} + \Delta_{\text{hyst}}$ $\rightarrow$ `OR-Tools` validates $\rightarrow$ make-before-break migration reduces chain latency.
- **Scenario C (Predicted Degradation):** `XGBoost` forecasts latency spike $\rightarrow$ proactive rescheduling evaluated $\rightarrow$ if net-beneficial & feasible, migrates before SLO violation occurs.
- **Scenario D (Infeasible Placement):** `MAPPO` candidate fails `OR-Tools` $\rightarrow$ bounded repair attempted $\rightarrow$ if repair fails/times out, `ADMISSION_REJECTED` (`NO_FEASIBLE_PLACEMENT`), **preserving running state**.
- **Scenario E (Worker Node Failure):** `a_n(t)=0` $\rightarrow$ node masked out $\rightarrow$ emergency rescheduling of affected pods to eligible nodes; new arrivals rejected if capacity exhausted.
- **Scenario F (Migration Failure):** Target pod fails readiness check $\rightarrow$ `Migration Mgr` aborts, terminates target pod, rolls back to $x^{\text{prev}}$, and logs `rolled_back=true`.
