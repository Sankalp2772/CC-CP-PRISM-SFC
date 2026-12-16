# PRISM-SFC Phase 6.9 — Kubernetes Operations & Rollback

## 1. Minimal Deployment Patching
- `build_minimal_node_patch()` updates only `spec.template.spec.nodeSelector["kubernetes.io/hostname"]` and includes `metadata.resourceVersion` for optimistic concurrency.
- Unrelated Deployment fields (replicas, probes, env, volumes, resource requests/limits) are preserved.

## 2. Readiness & Rollback Semantics
- After `patch_namespaced_deployment()`, `execute_deployment_patch()` verifies Ready Pods on the target node.
- If readiness is not verified, it patches back to `previous_node` and records `rolled_back=True` (or `manual_intervention_required=True` if rollback fails).
- **Limitation:** Single-replica Deployments may experience downtime during replacement; transparent live stateful pod migration is not claimed.
