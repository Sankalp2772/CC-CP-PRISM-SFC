# PRISM-SFC Phase 6.9 — Kubernetes Deployment & Least-Privilege RBAC

## 1. RBAC Manifests (`deployment/kubernetes/`)
- **Read-Only Discovery:** `deployment/kubernetes/rbac_readonly.yaml` (`ClusterRole` for `nodes` get/list; `Role` in `prism-sfc-test` for `pods` and `deployments` get/list).
- **Controlled Write:** `deployment/kubernetes/rbac_controlled_write.yaml` (`Role` in `prism-sfc-test` for `deployments` get/list/patch and `pods` get/list). No `cluster-admin`, no wildcard `*`, no `secrets` access.

## 2. Sample Test Workload
- `deployment/kubernetes/sample_workload.yaml`: Single-microservice `prism-api-gateway` Deployment labeled `app.kubernetes.io/part-of=prism-sfc` and `app.kubernetes.io/component=api-gateway`.
