"""Live KIND/Kubernetes cluster validation script for PRISM-SFC (requires running cluster)."""

from __future__ import annotations

import subprocess
import sys

from src.kubernetes_adapter.adapter import KubernetesAdapter
from src.kubernetes_adapter.config import KubernetesAdapterConfig


def main() -> int:
    cfg = KubernetesAdapterConfig(
        execution_mode="kubernetes",
        adapter_enabled=True,
        write_enabled=False,
        namespace="prism-sfc-test",
    )
    adapter = KubernetesAdapter(cfg)
    ok, msg = adapter.client.connect()
    if not ok:
        print(f"BLOCKED: {msg}")
        return 1

    print("1. Connected to Kubernetes API.")
    subprocess.run(["kubectl", "create", "namespace", "prism-sfc-test"], check=False)
    subprocess.run(["kubectl", "apply", "-f", "deployment/kubernetes/sample_workload.yaml"], check=True)
    nodes, workloads = adapter.discover()
    print(f"2. Discovered {len(nodes)} worker nodes and {len(workloads)} PRISM-SFC workloads.")
    if nodes and workloads:
        patches = adapter.dry_run_placement(workloads, {workloads[0].ms_id: nodes[0].node_name})
        print(f"3. Dry-run patch generated for {patches[0].deployment_name} -> {patches[0].target_node}")
    subprocess.run(["kubectl", "delete", "namespace", "prism-sfc-test"], check=False)
    print("4. Cleaned up prism-sfc-test namespace.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
