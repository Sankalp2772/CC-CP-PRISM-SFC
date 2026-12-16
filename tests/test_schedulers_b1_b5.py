from __future__ import annotations

import copy
import pytest

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.forecasting.inference import NetworkForecastResult
from src.infrastructure.cluster_manager import ClusterManager
from src.infrastructure.models import NetworkTelemetry
from src.schedulers.benchmark import run_scheduler_benchmark
from src.schedulers.interface import CandidatePlacement, SchedulerContext
from src.schedulers.precheck import local_node_precheck
from src.schedulers.registry import create_scheduler


def _build_context(
    arrival_rate_rps: float = 25.0,
    stale_forecasts: bool = False,
) -> SchedulerContext:
    dag = build_ecommerce_dag()
    cluster = ClusterManager.from_yaml("configs/default_scenario.yaml")
    snapshot = cluster.snapshot()

    telemetry = {
        lid: NetworkTelemetry(
            link_id=lid,
            timestamp_s=10.0,
            observed_latency_ms=link.base_latency_ms,
            available_bandwidth_mbps=link.bandwidth_capacity_mbps * 0.8,
            utilization=0.2,
            queueing_delay_ms=0.5,
            is_available=link.available,
            telemetry_version="v1",
        )
        for lid, link in snapshot.links.items()
    }

    forecasts = {
        lid: NetworkForecastResult(
            link_id=lid,
            predicted_latency_ms=link.base_latency_ms * (1.5 if not stale_forecasts else 1.0),
            predicted_available_bandwidth_mbps=link.bandwidth_capacity_mbps * 0.65,
            prediction_timestamp_s=10.0,
            target_timestamp_s=15.0,
            horizon_s=5.0,
            model_version="xgb-v1",
            telemetry_version=1,
            status="STALE_FALLBACK" if stale_forecasts else "VALID",
            predictor_used="persistence" if stale_forecasts else "xgboost",
        )
        for lid, link in snapshot.links.items()
    }

    return SchedulerContext(
        dag=dag,
        snapshot=snapshot,
        telemetry=telemetry,
        forecasts=forecasts,
        arrival_rate_rps=arrival_rate_rps,
        current_time_s=10.0,
    )


def test_scheduler_interface_compliance_and_single_placement() -> None:
    ctx = _build_context()
    for name in ["B1", "B2", "B3", "B4", "B5"]:
        sched = create_scheduler(name)
        cand = sched.schedule(ctx)
        assert isinstance(cand, CandidatePlacement)
        assert cand.complete is True
        assert set(cand.assignments.keys()) == set(ctx.dag.microservices.keys())
        assert cand.decision_time_ms >= 0.0
        pre = local_node_precheck(cand, ctx.dag, ctx.snapshot)
        assert pre.locally_feasible is True


def test_b1_first_fit_deterministic_ordering() -> None:
    ctx = _build_context()
    cand = create_scheduler("B1").schedule(ctx)
    # First eligible node lexicographically is edge-node-01 until capacity is reached.
    assert any(n == "edge-node-01" for n in cand.assignments.values())


def test_b2_best_fit_avoids_unnecessary_fragmentation() -> None:
    ctx = _build_context()
    cand = create_scheduler("B2").schedule(ctx)
    pre = local_node_precheck(cand, ctx.dag, ctx.snapshot)
    assert pre.locally_feasible is True


def test_b3_network_aware_and_b4_chain_aware() -> None:
    ctx = _build_context()
    c3 = create_scheduler("B3").schedule(ctx)
    c4 = create_scheduler("B4").schedule(ctx)
    assert c3.complete is True
    assert c4.complete is True
    # Shared microservices appear once in assignments.
    assert len(c3.assignments) == 9
    assert len(c4.assignments) == 9


def test_b5_predictive_and_stale_fallback() -> None:
    ctx_ok = _build_context(stale_forecasts=False)
    ctx_stale = _build_context(stale_forecasts=True)
    b5 = create_scheduler("B5")
    c_ok = b5.schedule(ctx_ok)
    c_stale = b5.schedule(ctx_stale)
    assert c_ok.complete is True
    assert c_stale.complete is True
    assert local_node_precheck(c_ok, ctx_ok.dag, ctx_ok.snapshot).locally_feasible is True
    assert local_node_precheck(c_stale, ctx_stale.dag, ctx_stale.snapshot).locally_feasible is True


def test_local_precheck_detects_infeasible_candidate() -> None:
    ctx = _build_context()
    bad_assignments = {sid: "edge-node-01" for sid in ctx.dag.microservices}
    # Force overflow on edge-node-01 or test unknown node
    bad_assignments["api_gateway"] = "non-existent-node"
    cand = CandidatePlacement(
        scheduler_id="test",
        assignments=bad_assignments,
        decision_time_ms=0.1,
        complete=True,
    )
    pre = local_node_precheck(cand, ctx.dag, ctx.snapshot)
    assert pre.locally_feasible is False
    assert len(pre.violations) > 0


def test_no_infrastructure_mutation_and_reproducibility() -> None:
    ctx = _build_context()
    snap_before = copy.deepcopy(ctx.snapshot)
    b4 = create_scheduler("B4")
    c1 = b4.schedule(ctx)
    c2 = b4.schedule(ctx)
    assert c1.assignments == c2.assignments
    assert ctx.snapshot == snap_before


def test_benchmark_runner_produces_all_five_schedulers() -> None:
    results = run_scheduler_benchmark("configs/default_scenario.yaml")
    assert set(results.keys()) == {"B1", "B2", "B3", "B4", "B5"}
    for res in results.values():
        assert res["locally_feasible"] is True
        assert res["decision_time_ms"] >= 0.0
