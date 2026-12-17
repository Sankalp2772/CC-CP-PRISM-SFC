from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from src.api.app import app
from src.kubernetes_adapter.adapter import KubernetesAdapter
from src.kubernetes_adapter.config import KubernetesAdapterConfig
from src.kubernetes_adapter.discovery import discover_nodes, discover_workloads, parse_cpu_vcpu, parse_memory_mb
from src.kubernetes_adapter.models import DiscoveredWorkload
from src.kubernetes_adapter.placement_executor import build_minimal_node_patch, execute_deployment_patch


def test_default_simulation_mode_and_write_safety() -> None:
    cfg = KubernetesAdapterConfig()
    assert cfg.execution_mode == "simulation"
    assert cfg.write_enabled is False
    ok, _ = cfg.validate_for_write()
    assert ok is False

    cfg_k8s = KubernetesAdapterConfig(
        execution_mode="kubernetes", adapter_enabled=True, write_enabled=True, namespace="prism-sfc-test"
    )
    ok2, _ = cfg_k8s.validate_for_write()
    assert ok2 is True


def test_quantity_parsers_and_node_discovery_mock() -> None:
    assert parse_cpu_vcpu("500m") == 0.5
    assert parse_cpu_vcpu("4") == 4.0
    assert parse_memory_mb("8Gi") == 8192.0

    mock_core = MagicMock()
    cp_node = SimpleNamespace(
        metadata=SimpleNamespace(name="cp-1", uid="u0", labels={"node-role.kubernetes.io/control-plane": ""}),
        spec=SimpleNamespace(unschedulable=False),
        status=SimpleNamespace(conditions=[], capacity={"cpu": "4", "memory": "8Gi"}, allocatable={"cpu": "4", "memory": "8Gi"}),
    )
    w_node = SimpleNamespace(
        metadata=SimpleNamespace(name="worker-1", uid="u1", labels={"kubernetes.io/hostname": "worker-1"}),
        spec=SimpleNamespace(unschedulable=False),
        status=SimpleNamespace(
            conditions=[SimpleNamespace(type="Ready", status="True")],
            capacity={"cpu": "8", "memory": "16Gi"},
            allocatable={"cpu": "7500m", "memory": "15Gi"},
        ),
    )
    mock_core.list_node.return_value = SimpleNamespace(items=[cp_node, w_node])
    nodes = discover_nodes(mock_core, exclude_control_plane=True)
    assert len(nodes) == 1
    assert nodes[0].node_name == "worker-1"
    assert nodes[0].cpu_allocatable_vcpu == 7.5


def test_workload_discovery_and_dry_run_patch() -> None:
    mock_apps = MagicMock()
    mock_core = MagicMock()
    dep = SimpleNamespace(
        metadata=SimpleNamespace(
            name="prism-api-gateway", resource_version="101", labels={"app.kubernetes.io/component": "api-gateway"}
        ),
        spec=SimpleNamespace(replicas=1),
        status=SimpleNamespace(ready_replicas=1),
    )
    pod = SimpleNamespace(
        metadata=SimpleNamespace(name="prism-api-gateway-abc", uid="p1", labels={"app.kubernetes.io/component": "api-gateway"}),
        spec=SimpleNamespace(node_name="worker-1"),
        status=SimpleNamespace(container_statuses=[SimpleNamespace(restart_count=0)]),
    )
    mock_apps.list_namespaced_deployment.return_value = SimpleNamespace(items=[dep])
    mock_core.list_namespaced_pod.return_value = SimpleNamespace(items=[pod])

    workloads = discover_workloads(mock_apps, mock_core, namespace="prism-sfc-test")
    assert len(workloads) == 1
    assert workloads[0].ms_id == "api-gateway"
    assert workloads[0].assigned_nodes == ["worker-1"]

    patch = build_minimal_node_patch(workloads[0], "worker-2")
    assert patch.patch_body["spec"]["template"]["spec"]["nodeSelector"] == {"kubernetes.io/hostname": "worker-2"}


def test_controlled_write_readiness_and_rollback_mock() -> None:
    cfg = KubernetesAdapterConfig(
        execution_mode="kubernetes", adapter_enabled=True, write_enabled=True, namespace="prism-sfc-test"
    )
    w = DiscoveredWorkload(
        ms_id="api-gateway",
        deployment_name="prism-api-gateway",
        namespace="prism-sfc-test",
        resource_version="101",
        replicas=1,
        ready_replicas=1,
        assigned_nodes=["worker-1"],
        available=True,
    )
    mock_apps = MagicMock()
    mock_core = MagicMock()
    # Pod never becomes Ready on worker-2 -> triggers rollback to worker-1
    mock_core.list_namespaced_pod.return_value = SimpleNamespace(items=[])
    rec = execute_deployment_patch(mock_apps, mock_core, cfg, w, "worker-2", dry_run=False)
    assert rec.applied is True
    assert rec.ready_verified is False
    assert rec.rolled_back is True
    assert mock_apps.patch_namespaced_deployment.call_count == 2


def test_k8s_api_endpoints_default_simulation() -> None:
    client = TestClient(app)
    r = client.get("/api/k8s/status")
    assert r.status_code == 200
    assert r.json()["execution_mode"] == "simulation"
    assert r.json()["write_enabled"] is False
    r_tel = client.get("/api/k8s/telemetry-availability")
    assert r_tel.status_code == 200
    assert r_tel.json()["available"] is False


def test_prometheus_client_query_and_health(monkeypatch) -> None:
    from src.kubernetes_adapter.prometheus_client import PrometheusTelemetryClient

    class _Resp:
        def __init__(self, status_code: int, payload: dict) -> None:
            self.status_code = status_code
            self._payload = payload

        def raise_for_status(self) -> None:
            if self.status_code >= 400:
                raise RuntimeError("HTTP error")

        def json(self) -> dict:
            return self._payload

    def _fake_get(url: str, **kwargs):
        if url.endswith("/-/healthy"):
            return _Resp(200, {})
        q = kwargs.get("params", {}).get("query", "")
        val = "5.5" if "latency" in q else "200.0"
        return _Resp(200, {"data": {"result": [{"value": [1700000000, val]}]}})

    monkeypatch.setattr("httpx.get", _fake_get)
    client = PrometheusTelemetryClient("http://localhost:9090")
    ok, _ = client.check_health()
    assert ok is True
    tel = client.fetch_link_telemetry(["link-1-2"], capacity_mbps=1000.0)
    assert tel["link-1-2"].observed_latency_ms == 5.5
    assert tel["link-1-2"].available_bandwidth_mbps == 800.0
