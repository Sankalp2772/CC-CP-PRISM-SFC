from __future__ import annotations

import pytest

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.feasibility.bounded_repair import bounded_repair_placement
from src.feasibility.migration_validator import validate_migration_feasibility
from src.feasibility.ortools_solver import _STATUS_MAP
from src.feasibility.safe_fallback import preserve_existing_or_reject
from src.feasibility.validator import validate_global_feasibility
from src.infrastructure.cluster_manager import ClusterManager


def test_global_validation_feasible_and_incomplete_rejection() -> None:
    dag = build_ecommerce_dag()
    snap = ClusterManager.from_yaml("configs/default_scenario.yaml").snapshot()
    valid_assign = {ms_id: "edge-node-04" for ms_id in dag.microservices}
    res = validate_global_feasibility(valid_assign, dag, snap, arrival_rate_rps=25.0)
    assert res.feasible is True
    assert res.violations == []

    incomplete = dict(valid_assign)
    incomplete.pop("api-gateway")
    res_inc = validate_global_feasibility(incomplete, dag, snap)
    assert res_inc.feasible is False
    assert any(v.category == "COMPLETENESS" for v in res_inc.violations)


def test_node_cpu_and_unavailability_rejection() -> None:
    dag = build_ecommerce_dag()
    snap = ClusterManager.from_yaml("configs/default_scenario.yaml").snapshot()
    # edge-node-05 has 4.0 vCPU; placing all 9 services (~7.0 vCPU) exceeds CPU
    overload = {ms_id: "edge-node-05" for ms_id in dag.microservices}
    res = validate_global_feasibility(overload, dag, snap)
    assert res.feasible is False
    assert any(v.category == "NODE_CPU" for v in res.violations)

    # Mark edge-node-05 unavailable
    snap_unavail = snap.model_copy(
        update={
            "nodes": {
                **snap.nodes,
                "edge-node-05": snap.nodes["edge-node-05"].model_copy(update={"available": False}),
            }
        }
    )
    res_u = validate_global_feasibility(overload, dag, snap_unavail)
    assert res_u.feasible is False
    assert any(v.category == "NODE_AVAILABILITY" for v in res_u.violations)


def test_bounded_repair_minimum_hamming_and_revalidation() -> None:
    dag = build_ecommerce_dag()
    snap = ClusterManager.from_yaml("configs/default_scenario.yaml").snapshot()
    # Infeasible candidate: all on edge-node-05
    bad_assign = {ms_id: "edge-node-05" for ms_id in dag.microservices}
    rep = bounded_repair_placement(bad_assign, dag, snap, arrival_rate_rps=25.0, timeout_s=2.0)
    assert rep.repaired is True
    assert rep.solver_status in ("OPTIMAL", "FEASIBLE")
    assert rep.repaired_assignments is not None
    assert rep.hamming_distance > 0
    assert rep.revalidation is not None and rep.revalidation.feasible is True


def test_solver_status_map_and_safe_fallback() -> None:
    assert set(_STATUS_MAP.values()) == {"OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN", "MODEL_INVALID"}
    existing = {"api-gateway": "edge-node-04"}
    ok, preserved, _ = preserve_existing_or_reject(existing)
    assert ok is True
    assert preserved == existing

    ok2, none_assign, _ = preserve_existing_or_reject(None)
    assert ok2 is False
    assert none_assign is None


def test_migration_headroom_and_hysteresis() -> None:
    dag = build_ecommerce_dag()
    snap = ClusterManager.from_yaml("configs/default_scenario.yaml").snapshot()
    cur = {ms_id: "edge-node-04" for ms_id in dag.microservices}
    tgt = dict(cur)
    tgt["notification"] = "edge-node-01"
    # Hysteresis blocks tiny 1.0 ms improvement
    ok, viols = validate_migration_feasibility(cur, tgt, dag, snap, 20.0, 19.0, hysteresis_min_improvement_ms=5.0)
    assert ok is False
    assert any(v.category == "MIGRATION_HEADROOM" for v in viols)

    # Sufficient improvement passes
    ok2, viols2 = validate_migration_feasibility(cur, tgt, dag, snap, 30.0, 20.0, hysteresis_min_improvement_ms=5.0)
    assert ok2 is True
    assert viols2 == []


def test_shared_link_capacity_boundary_and_overload_rejection() -> None:
    dag = build_ecommerce_dag()
    snap = ClusterManager.from_yaml("configs/default_scenario.yaml").snapshot()
    # Place api-gateway on edge-node-01 and authentication on edge-node-05 (link-1-5 has 200 Mbps)
    assign = {ms_id: "edge-node-04" for ms_id in dag.microservices}
    assign["api-gateway"] = "edge-node-01"
    # Saturate link-1-2 with existing traffic so candidate traffic exceeds capacity
    saturated_links = {
        **snap.links,
        "link-1-2": snap.links["link-1-2"].model_copy(update={"offered_traffic_mbps": 499.0}),
    }
    snap_sat = snap.model_copy(update={"links": saturated_links})
    res = validate_global_feasibility(assign, dag, snap_sat, arrival_rate_rps=50.0)
    assert res.feasible is False
    assert any(v.category == "LINK_BANDWIDTH" for v in res.violations)


def test_complete_chain_slo_violation_and_async_notification_exclusion() -> None:
    dag = build_ecommerce_dag()
    snap = ClusterManager.from_yaml("configs/default_scenario.yaml").snapshot()
    # Place notification on slow edge-node-05; synchronous workflows should still pass
    assign = {ms_id: "edge-node-04" for ms_id in dag.microservices}
    assign["notification"] = "edge-node-05"
    res_ok = validate_global_feasibility(assign, dag, snap, arrival_rate_rps=25.0, slo_safety_margin_ms=5.0)
    assert res_ok.feasible is True

    # Huge safety margin triggers WORKFLOW_SLO violation
    res_slo = validate_global_feasibility(assign, dag, snap, arrival_rate_rps=25.0, slo_safety_margin_ms=200.0)
    assert res_slo.feasible is False
    assert any(v.category == "WORKFLOW_SLO" for v in res_slo.violations)


def test_failed_repair_preserves_existing_placement() -> None:
    dag = build_ecommerce_dag()
    snap = ClusterManager.from_yaml("configs/default_scenario.yaml").snapshot()
    existing = {ms_id: "edge-node-04" for ms_id in dag.microservices}
    bad = {ms_id: "edge-node-05" for ms_id in dag.microservices}
    # Impossible SLO margin forces INFEASIBLE
    rep = bounded_repair_placement(
        bad, dag, snap, arrival_rate_rps=25.0, slo_safety_margin_ms=500.0, existing_assignments=existing
    )
    assert rep.repaired is False
    assert rep.fallback_used is True
    assert rep.repaired_assignments == existing
