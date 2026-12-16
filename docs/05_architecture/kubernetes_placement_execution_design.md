# Kubernetes Placement Execution Design (Phase 4.4)

- **Translation to K8s Operations:** Validated `PlacementDecision` translates to pod scheduling constraints (`nodeSelector` / `nodeName` / custom scheduler binding) on eligible nodes.
- **Stateless Migration & Verification:** Kubernetes does **not** provide transparent live container migration. Rescheduling uses Deployment/ReplicaSet rolling updates or make-before-break pod creation:
  1. Verify target node eligibility & headroom.
  2. Create replacement pod on target node; wait for `Ready` probe.
  3. Verify Service endpoint update; terminate old pod.
  4. **Safe Rollback:** If readiness times out, delete failed target pod and preserve source pod.
