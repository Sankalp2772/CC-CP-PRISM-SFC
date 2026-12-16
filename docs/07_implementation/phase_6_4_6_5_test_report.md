# PRISM-SFC Phase 6.4–6.5 — Test Report

**Command:** `.\.venv\Scripts\python.exe -m pytest -v`
**Result:** `43 passed in 8.88s` (0 failed, 0 skipped).

## Breakdown
- `tests/test_phase_6_1_foundation.py`: 11 passed (Phase 6.1 regression).
- `tests/test_forecasting_*.py`: 10 passed (Phase 6.2 regression).
- `tests/test_schedulers_b1_b5.py`: 8 passed (Phase 6.3 regression).
- `tests/test_feasibility_and_repair.py`: 8 passed (Phase 6.4 global validation, CPU/unavailability, shared-link bandwidth boundary, SLO + async notification exclusion, bounded repair + revalidation, 5-status map + safe fallback, migration headroom + hysteresis).
- `tests/test_mappo_and_integration.py`: 6 passed (Phase 6.5 Gymnasium env, MAPPO actor-critic update + checkpointing, PPO exclusion of repaired/rejected actions, action mask unavailability blocking, B1–B5 global feasibility gate integration, smoke comparison).
