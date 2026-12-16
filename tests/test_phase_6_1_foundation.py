"""Comprehensive Phase 6.1 unit and integration tests for PRISM-SFC."""

from __future__ import annotations

from pathlib import Path
import pytest
import simpy

from src.application_model.ecommerce_dag import build_ecommerce_dag, compute_edge_rates, validate_dag_acyclicity
from src.application_model.models import DependencyEdge, ResourceDemand
from src.infrastructure.cluster_manager import ClusterManager
from src.infrastructure.models import EdgeNode, NetworkLink
from simulation.environment.sim_engine import PrismSimulationEngine
from simulation.network.network_simulator import NetworkSimulator

CONFIG_PATH = Path(__file__).resolve().parent.parent / "configs" / "default_scenario.yaml"


def _default_placement() -> dict[str, str]:
    return {
        "api-gateway": "edge-node-01",
        "authentication": "edge-node-01",
        "product-catalogue": "edge-node-02",
        "shopping-cart": "edge-node-02",
        "order-management": "edge-node-03",
        "inventory": "edge-node-03",
        "payment-processing": "edge-node-04",
        "fraud-detection": "edge-node-04",
        "notification": "edge-node-05",
    }


def test_ecommerce_nine_services_and_acyclicity() -> None:
    dag = build_ecommerce_dag()
    assert len(dag.microservices) == 9
    expected = {
        "api-gateway", "authentication", "product-catalogue", "shopping-cart",
        "order-management", "inventory", "payment-processing", "fraud-detection", "notification",
    }
    assert set(dag.microservices.keys()) == expected
    validate_dag_acyclicity(dag)


def test_cycle_rejection() -> None:
    dag = build_ecommerce_dag()
    dag.edges["e-cycle"] = DependencyEdge(
        edge_id="e-cycle", source_ms="fraud-detection", target_ms="api-gateway", payload_mb=0.1
    )
    with pytest.raises(ValueError, match="cycle"):
        validate_dag_acyclicity(dag)


def test_shared_microservice_and_edge_rate_aggregation() -> None:
    dag = build_ecommerce_dag()
    rates = compute_edge_rates(dag, arrival_rate_rps=100.0)
    # e-gw-auth is shared across w1 (0.5), w2 (0.3), w3 (0.2) -> 100.0 * 1.0 = 100.0
    assert pytest.approx(rates["e-gw-auth"], rel=1e-6) == 100.0
    # e-ord-pay is only in w3 (0.2) with pi=0.9 -> 18.0
    assert pytest.approx(rates["e-ord-pay"], rel=1e-6) == 18.0


def test_node_cpu_memory_accounting_and_overflow_rejection() -> None:
    cluster = ClusterManager.from_yaml(CONFIG_PATH)
    dag = build_ecommerce_dag()
    placement = _default_placement()
    cluster.apply_placement(placement, dag)
    snap = cluster.snapshot()
    # edge-node-01 hosts api-gateway (0.5 vCPU, 256 MB) + authentication (0.5 vCPU, 256 MB)
    assert pytest.approx(snap.nodes["edge-node-01"].cpu_available_vcpu) == 3.0
    assert snap.nodes["edge-node-01"].memory_available_mb == 8192 - 512

    # Overload edge-node-05 (4 vCPU, 4096 MB) with fraud-detection (2048 MB) + payment (1024 MB) + catalogue (512) + order (512) + inventory (512) -> > 4096 MB
    bad_placement = dict(placement)
    for ms in ["fraud-detection", "payment-processing", "product-catalogue", "order-management", "inventory"]:
        bad_placement[ms] = "edge-node-05"
    with pytest.raises(ValueError, match="Insufficient resources"):
        cluster.apply_placement(bad_placement, dag)


def test_link_capacity_residual_bandwidth_and_overload_queueing() -> None:
    link = NetworkLink(
        link_id="l1", source_node="n1", target_node="n2", base_latency_ms=5.0, bandwidth_capacity_mbps=100.0
    )
    link.offered_traffic_mbps = 40.0
    assert link.used_bandwidth_mbps == 40.0
    assert link.available_bandwidth_mbps == 60.0
    assert pytest.approx(link.utilization) == 0.4

    # Overload: offered > capacity
    link.offered_traffic_mbps = 150.0
    assert link.used_bandwidth_mbps == 100.0
    assert link.available_bandwidth_mbps == 0.0
    assert link.utilization == 1.0


def test_simpy_link_queueing_delay_and_failure_recovery() -> None:
    cluster = ClusterManager.from_yaml(CONFIG_PATH)
    env = simpy.Environment()
    net = NetworkSimulator(env, cluster)

    # Concurrent transmissions on link-1-2 induce non-zero queueing delay in ms
    delays = []

    def sender():
        d = yield env.process(net.transmit("edge-node-01", "edge-node-02", 50.0))
        delays.append(d)

    env.process(sender())
    env.process(sender())
    env.run()
    assert len(delays) == 2
    assert cluster.links["link-1-2"].queueing_delay_ms > 0.0

    # Link failure and recovery
    net.set_link_availability("link-1-2", False)
    assert cluster.links["link-1-2"].available_bandwidth_mbps == 0.0
    net.set_link_availability("link-1-2", True)
    assert cluster.links["link-1-2"].available_bandwidth_mbps == 500.0


def test_parallel_sync_async_notification_and_determinism() -> None:
    dag = build_ecommerce_dag()
    c1 = ClusterManager.from_yaml(CONFIG_PATH)
    c1.apply_placement(_default_placement(), dag)
    res1 = PrismSimulationEngine(dag, c1, workload_seed=42, network_seed=101).run(arrival_rate_rps=25.0, duration_s=2.0)

    c2 = ClusterManager.from_yaml(CONFIG_PATH)
    c2.apply_placement(_default_placement(), dag)
    res2 = PrismSimulationEngine(dag, c2, workload_seed=42, network_seed=101).run(arrival_rate_rps=25.0, duration_s=2.0)

    assert res1.completed_requests > 0
    assert res1.completed_requests == res2.completed_requests
    assert res1.latencies_ms == res2.latencies_ms
    assert res1.async_notifications_completed == res2.async_notifications_completed


def test_invalid_input_rejection() -> None:
    with pytest.raises(Exception):
        ResourceDemand(cpu_vcpu=-1.0, memory_mb=256)
    with pytest.raises(Exception):
        EdgeNode(
            node_id="n1", cpu_capacity_vcpu=4.0, memory_capacity_mb=1024,
            cpu_available_vcpu=8.0, memory_available_mb=512,
        )


def test_atomic_failed_placement_preserves_state() -> None:
    cluster = ClusterManager.from_yaml(CONFIG_PATH)
    dag = build_ecommerce_dag()
    valid = _default_placement()
    cluster.apply_placement(valid, dag)
    before = cluster.snapshot()

    bad = dict(valid)
    for ms in ["fraud-detection", "payment-processing", "product-catalogue", "order-management", "inventory"]:
        bad[ms] = "edge-node-05"
    with pytest.raises(ValueError, match="Insufficient resources"):
        cluster.apply_placement(bad, dag)

    after = cluster.snapshot()
    assert after.state_version == before.state_version
    assert after.nodes["edge-node-01"].cpu_available_vcpu == before.nodes["edge-node-01"].cpu_available_vcpu
    assert after.placement.assignments == before.placement.assignments


def test_snapshot_immutability_and_node_failure_recovery() -> None:
    cluster = ClusterManager.from_yaml(CONFIG_PATH)
    snap = cluster.snapshot()
    with pytest.raises(Exception):
        snap.state_version = 999  # type: ignore[misc]

    cluster.set_node_availability("edge-node-05", False)
    assert not cluster.nodes["edge-node-05"].available
    cluster.set_node_availability("edge-node-05", True)
    assert cluster.nodes["edge-node-05"].available
    assert cluster.get_path_links("edge-node-01", "non-existent") == []


def test_independent_random_streams() -> None:
    dag = build_ecommerce_dag()
    c1 = ClusterManager.from_yaml(CONFIG_PATH)
    c1.apply_placement(_default_placement(), dag)
    r1 = PrismSimulationEngine(dag, c1, workload_seed=42, network_seed=101).run(arrival_rate_rps=25.0, duration_s=2.0)

    c2 = ClusterManager.from_yaml(CONFIG_PATH)
    c2.apply_placement(_default_placement(), dag)
    # Changing network_seed must not alter workload_rng stream
    r2 = PrismSimulationEngine(dag, c2, workload_seed=42, network_seed=999).run(arrival_rate_rps=25.0, duration_s=2.0)
    assert r1.completed_requests == r2.completed_requests
    assert r1.latencies_ms == r2.latencies_ms
