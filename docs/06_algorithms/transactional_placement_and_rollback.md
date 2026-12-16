# Transactional Placement and Rollback (Phase 5.6)

## 1. Eight-Phase Safe Transaction
1. **Prepare:** Lock target `state_version` and build `PlacementDecision` / `MigrationPlan`.
2. **Validate:** Confirm `FeasibilityResult == ADMITTED` and `state_version` current.
3. **Reserve:** Tentatively reserve target node CPU/memory and link bandwidth.
4. **Execute:** Deploy new pods (initial placement) or instantiate target pods (make-before-break migration).
5. **Verify Readiness:** Confirm all target pods report `Ready`.
6. **Commit:** Atomically update `PodPlacementState` and increment `state_version`.
7. **Release:** For migrations, drain and terminate old pods and release source resources.
8. **Rollback on Failure:** If Step 4 or 5 fails, release target reservations, terminate failed target pods, and preserve $x^{\text{prev}}$ untouched.
