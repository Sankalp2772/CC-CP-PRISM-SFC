# Solver Failure and Safe Fallback (Phase 5.5)

| Solver Status | Meaning & Cause | Safe Fallback Behavior |
| :--- | :--- | :--- |
| **`OPTIMAL` / `FEASIBLE`** | Valid repaired placement found within $\tau_{\text{repair}}$ | Commit repaired placement and log diff report. |
| **`INFEASIBLE`** | Proven no placement satisfies Priority 1 & 2 constraints | Reject new admission (`ADMISSION_REJECTED`); **preserve existing running placement**. |
| **`UNKNOWN` (Timeout)** | CP-SAT exceeded $\tau_{\text{repair}}$ (**not** proof of infeasibility) | Abort repair; reject new admission or retain $x^{\text{prev}}$ if rescheduling. |
| **`MODEL_INVALID` / Exception** | Malformed input or solver error | Log diagnostic error; fall back to safe rejection / no-op without mutating cluster state. |
