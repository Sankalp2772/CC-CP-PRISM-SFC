# PRISM-SFC Phase 6.9 — Kubernetes Adapter Architecture

**Status:** `PHASE 6.9 — APPROVED` (unit & mocked integration validated; live-cluster execution not performed in this environment).

## 1. Execution Modes & Safety Controls
- **Default:** `execution_mode: simulation` (`configs/kubernetes_adapter.yaml`).
- **Kubernetes Opt-In:** Requires `PRISM_EXECUTION_MODE=kubernetes`.
- **Controlled Writes:** Requires `execution_mode=kubernetes`, `adapter_enabled=True`, `write_enabled=True`, and `namespace in allowed_namespaces`.
- **No Silent Fallback:** Kubernetes connection errors return structured errors rather than silently falling back to simulation.

## 2. Package Structure (`src/kubernetes_adapter/`)
- `config.py`: `KubernetesAdapterConfig`
- `models.py`: `DiscoveredNode`, `DiscoveredWorkload`, `NetworkTelemetryAvailability`, `DryRunPatch`, `ExecutionRecord`
- `client.py`: `KubernetesClientWrapper`
- `discovery.py`: `parse_cpu_vcpu`, `parse_memory_mb`, `discover_nodes`, `discover_workloads`
- `placement_executor.py`: `build_minimal_node_patch`, `execute_deployment_patch`
- `adapter.py`: `KubernetesAdapter`
