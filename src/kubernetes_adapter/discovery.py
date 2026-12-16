"""Kubernetes node and PRISM-SFC workload discovery."""

from __future__ import annotations

from typing import Dict, List

from src.kubernetes_adapter.models import DiscoveredNode, DiscoveredWorkload


def parse_cpu_vcpu(raw: str) -> float:
    """Parse Kubernetes CPU quantity (e.g. '4', '500m', '250000u') into vCPU."""
    s = str(raw).strip()
    if s.endswith("m"):
        return float(s[:-1]) / 1000.0
    if s.endswith("u"):
        return float(s[:-1]) / 1_000_000.0
    if s.endswith("n"):
        return float(s[:-1]) / 1_000_000_000.0
    return float(s)


def parse_memory_mb(raw: str) -> float:
    """Parse Kubernetes memory quantity (e.g. '8192Mi', '8Gi', '1000M') into MiB."""
    s = str(raw).strip()
    units = {
        "Ki": 1.0 / 1024.0,
        "Mi": 1.0,
        "Gi": 1024.0,
        "Ti": 1024.0 * 1024.0,
        "K": 1000.0 / (1024.0 * 1024.0),
        "M": 1_000_000.0 / (1024.0 * 1024.0),
        "G": 1_000_000_000.0 / (1024.0 * 1024.0),
    }
    for suffix, mult in units.items():
        if s.endswith(suffix):
            return float(s[: -len(suffix)]) * mult
    return float(s) / (1024.0 * 1024.0)


def discover_nodes(core_v1, exclude_control_plane: bool = True, timeout_s: float = 10.0) -> List[DiscoveredNode]:
    """Discover Kubernetes worker nodes via CoreV1Api."""
    resp = core_v1.list_node(_request_timeout=timeout_s)
    nodes: List[DiscoveredNode] = []
    for item in resp.items:
        labels = dict(item.metadata.labels or {})
        is_cp = (
            "node-role.kubernetes.io/control-plane" in labels
            or "node-role.kubernetes.io/master" in labels
        )
        if exclude_control_plane and is_cp:
            continue
        ready = any(
            c.type == "Ready" and c.status == "True"
            for c in (item.status.conditions or [])
        )
        schedulable = not bool(item.spec.unschedulable)
        cap = item.status.capacity or {}
        alloc = item.status.allocatable or {}
        nodes.append(
            DiscoveredNode(
                node_name=item.metadata.name,
                uid=item.metadata.uid or "",
                ready=ready,
                schedulable=schedulable,
                is_control_plane=is_cp,
                cpu_capacity_vcpu=parse_cpu_vcpu(cap.get("cpu", "0")),
                cpu_allocatable_vcpu=parse_cpu_vcpu(alloc.get("cpu", "0")),
                memory_capacity_mb=parse_memory_mb(cap.get("memory", "0")),
                memory_allocatable_mb=parse_memory_mb(alloc.get("memory", "0")),
                labels=labels,
            )
        )
    return nodes


def discover_workloads(
    apps_v1,
    core_v1,
    namespace: str,
    label_selector: str = "app.kubernetes.io/part-of=prism-sfc",
    timeout_s: float = 10.0,
) -> List[DiscoveredWorkload]:
    """Discover PRISM-SFC Deployments and their Pods in the configured namespace."""
    deps = apps_v1.list_namespaced_deployment(
        namespace=namespace, label_selector=label_selector, _request_timeout=timeout_s
    )
    pods = core_v1.list_namespaced_pod(
        namespace=namespace, label_selector=label_selector, _request_timeout=timeout_s
    )
    pods_by_comp: Dict[str, list] = {}
    for p in pods.items:
        comp = (p.metadata.labels or {}).get("app.kubernetes.io/component", "")
        if comp:
            pods_by_comp.setdefault(comp, []).append(p)

    workloads: List[DiscoveredWorkload] = []
    for d in deps.items:
        comp = (d.metadata.labels or {}).get("app.kubernetes.io/component", "")
        if not comp:
            continue
        comp_pods = pods_by_comp.get(comp, [])
        assigned = sorted({p.spec.node_name for p in comp_pods if p.spec and p.spec.node_name})
        restarts = sum(
            sum(cs.restart_count for cs in (p.status.container_statuses or []))
            for p in comp_pods
            if p.status
        )
        replicas = int(d.spec.replicas or 0)
        ready_rep = int((d.status.ready_replicas or 0) if d.status else 0)
        workloads.append(
            DiscoveredWorkload(
                ms_id=comp,
                deployment_name=d.metadata.name,
                namespace=namespace,
                resource_version=d.metadata.resource_version or "",
                replicas=replicas,
                ready_replicas=ready_rep,
                assigned_nodes=assigned,
                pod_names=[p.metadata.name for p in comp_pods],
                pod_uids=[p.metadata.uid or "" for p in comp_pods],
                restart_count=restarts,
                available=(ready_rep >= replicas and replicas > 0),
            )
        )
    return workloads
