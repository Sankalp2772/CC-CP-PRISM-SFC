# Integrated Scheduling Algorithm (Phase 5.4)

1. **Telemetry & Features:** Collect normalized telemetry; flag `stale_l`.
2. **XGBoost Forecast:** Predict $(\hat{d}_l, \hat{B}_l^{\text{avail}})$ or apply conservative fallback $(\tilde{d}_l, \tilde{B}_l^{\text{avail}})$. *(Distinct from RL policy output.)*
3. **Observation & Mask:** Build `SchedulerObservation` + `ActionMask`.
4. **Candidate Generation:** Selected scheduler (`MAPPO` / `Centralized RL` / `Heuristic`) proposes `CandidatePlacement`.
5. **Hybrid Feasibility Gate:** `OR-Tools` validates/repairs Priority 1 & 2 constraints; reject safely if unrepairable.
6. **Migration Gate:** If rescheduling, verify headroom + net-benefit $> \sum c_i^{\text{mig}} m_i + \Delta_{\text{hyst}}$.
7. **Commit & Feedback:** Apply validated plan to `SimPy`, record 16 metrics, and return RL reward/feedback.
