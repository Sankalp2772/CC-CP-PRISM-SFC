"""High-level KubernetesAdapter coordinating discovery, telemetry, dry-run, and execution."""

from __future__ import annotations

from typing import Dict, List

from src.kubernetes_adapter.client import KubernetesClientWrapper
from src.kubernetes_adapter.config import KubernetesAdapterConfig
from src.kubernetes_adapter.discovery import discover_nodes, discover_workloads
from src.kubernetes_adapter.models import (
    DiscoveredNode,
    DiscoveredWorkload,
    DryRunPatch,
    ExecutionRecord,
    NetworkTelemetryAvailability,
)
from src.kubernetes_adapter.placement_executor import build_minimal_node_patch, execute_deployment_patch
from src.kubernetes_adapter.prometheus_client import PrometheusTelemetryClient


class KubernetesAdapter:
    """Clean boundary between PRISM-SFC orchestration and Kubernetes API."""

    def __init__(self, cfg: KubernetesAdapterConfig | None = None) -> None:
        self.cfg = cfg or KubernetesAdapterConfig.from_env()
        self.client = KubernetesClientWrapper(self.cfg)
        self.prometheus = PrometheusTelemetryClient(self.cfg.prometheus_endpoint, timeout_s=self.cfg.operation_timeout_s)
        self.history: List[ExecutionRecord] = []

    def status(self) -> Dict:
        return {
            "execution_mode": self.cfg.execution_mode,
            "adapter_enabled": self.cfg.adapter_enabled,
            "write_enabled": self.cfg.write_enabled,
            "namespace": self.cfg.namespace,
            "context": self.cfg.context or "default",
            "connected": self.client.connected,
            "last_error": self.client.last_error,
        }

    def network_telemetry_status(self) -> NetworkTelemetryAvailability:
        if self.cfg.prometheus_endpoint:
            ok, msg = self.prometheus.check_health()
            return NetworkTelemetryAvailability(
                available=ok,
                source="prometheus" if ok else "unavailable",
                stale=not ok,
                reason=msg,
            )
        return NetworkTelemetryAvailability()

    def discover(self) -> tuple[List[DiscoveredNode], List[DiscoveredWorkload]]:
        if not self.client.connected:
            ok, msg = self.client.connect()
            if not ok:
                raise RuntimeError(msg)
        nodes = discover_nodes(
            self.client.core_v1,
            exclude_control_plane=self.cfg.exclude_control_plane,
            timeout_s=self.cfg.operation_timeout_s,
        )
        workloads = discover_workloads(
            self.client.apps_v1,
            self.client.core_v1,
            namespace=self.cfg.namespace,
            label_selector=self.cfg.label_selector,
            timeout_s=self.cfg.operation_timeout_s,
        )
        return nodes, workloads

    def dry_run_placement(
        self,
        workloads: List[DiscoveredWorkload],
        target_assignments: Dict[str, str],
    ) -> List[DryRunPatch]:
        return [
            build_minimal_node_patch(w, target_assignments[w.ms_id])
            for w in workloads
            if w.ms_id in target_assignments
        ]

    def execute_placement(
        self,
        workloads: List[DiscoveredWorkload],
        target_assignments: Dict[str, str],
        dry_run: bool = True,
    ) -> List[ExecutionRecord]:
        records: List[ExecutionRecord] = []
        for w in workloads:
            if w.ms_id not in target_assignments:
                continue
            rec = execute_deployment_patch(
                apps_v1=self.client.apps_v1,
                core_v1=self.client.core_v1,
                cfg=self.cfg,
                workload=w,
                target_node=target_assignments[w.ms_id],
                dry_run=dry_run,
            )
            records.append(rec)
            self.history.append(rec)
        return records
