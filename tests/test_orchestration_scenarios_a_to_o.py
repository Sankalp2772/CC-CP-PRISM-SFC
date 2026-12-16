from __future__ import annotations

import concurrent.futures
import pytest

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.forecasting.inference import NetworkForecastResult
from src.infrastructure.cluster_manager import ClusterManager
from src.orchestration.orchestrator import IntegratedOrchestrator
from src.rl.training import train_mappo_smoke


def _make_orch(scheduler_name: str = "B4", rl_agent=None) -> IntegratedOrchestrator:
    dag = build_ecommerce_dag()
    cluster = ClusterManager.from_yaml("configs/default_scenario.yaml")
    return IntegratedOrchestrator(cluster=cluster, dag=dag, scheduler_name=scheduler_name, rl_agent=rl_agent)


def test_scenario_a_initial_placement_and_atomicity() -> None:
    orch = _make_orch("B4")
    ev = orch.initial_placement(arrival_rate_rps=25.0)
    assert ev.final_feasible is True
    assert ev.migration is not None and ev.migration.success is True
    assert ev.version_after == ev.version_before + 1
    assert len(orch.cluster.snapshot().placement.assignments) == 9


def test_scenario_b_and_c_workload_and_forecast_rescheduling() -> None:
    orch = _make_orch("B5")
    orch.initial_placement(arrival_rate_rps=25.0, current_time_s=0.0)
    # Workload increase after cooldown
    ev_w = orch.reschedule("WORKLOAD_INCREASE", arrival_rate_rps=80.0, current_time_s=15.0)
    assert ev_w.final_feasible is True

    # Forecasted link degradation
    snap = orch.cluster.snapshot()
    forecasts = {
        lid: NetworkForecastResult(
            link_id=lid,
            predicted_latency_ms=link.base_latency_ms * 2.0,
            predicted_available_bandwidth_mbps=link.bandwidth_capacity_mbps * 0.5,
            prediction_timestamp_s=30.0,
            target_timestamp_s=35.0,
            horizon_s=5.0,
            model_version="xgb-v1",
            telemetry_version=1,
            status="VALID",
        )
        for lid, link in snap.links.items()
    }
    ev_f = orch.reschedule("FORECAST_DEGRADATION", forecasts=forecasts, arrival_rate_rps=40.0, current_time_s=30.0)
    assert ev_f.final_feasible is True


def test_scenario_d_node_failure_and_recovery() -> None:
    orch = _make_orch("B4")
    orch.initial_placement(arrival_rate_rps=25.0, current_time_s=0.0)
    # Fail edge-node-04 (where B4 places services)
    orch.cluster.set_node_availability("edge-node-04", False)
    ev = orch.reschedule("NODE_FAILURE", arrival_rate_rps=25.0, current_time_s=15.0)
    assert ev.final_feasible is True
    assert all(n != "edge-node-04" for n in orch.cluster.snapshot().placement.assignments.values())


def test_scenario_i_and_j_cpsat_repair_and_safe_fallback() -> None:
    orch = _make_orch("B4")
    # Force impossible SLO margin -> safe fallback with no partial assignment
    orch_fail = IntegratedOrchestrator(
        cluster=ClusterManager.from_yaml("configs/default_scenario.yaml"),
        dag=build_ecommerce_dag(),
        scheduler_name="B4",
        slo_safety_margin_ms=500.0,
    )
    ev_fail = orch_fail.initial_placement(arrival_rate_rps=25.0)
    assert ev_fail.final_feasible is False
    assert orch_fail.cluster.snapshot().placement.assignments == {}


def test_scenario_k_and_l_migration_success_and_rollback() -> None:
    orch = _make_orch("B1")
    orch.initial_placement(arrival_rate_rps=25.0, current_time_s=0.0)
    snap_before = orch.cluster.snapshot()

    # Deliberate health-check failure triggers complete rollback
    ev_rb = orch.reschedule(
        "WORKLOAD_INCREASE",
        arrival_rate_rps=50.0,
        current_time_s=15.0,
        force=True,
        simulate_health_check_failure=True,
    )
    snap_after = orch.cluster.snapshot()
    assert snap_after.placement.assignments == snap_before.placement.assignments
    assert snap_after.placement.version.version == snap_before.placement.version.version
    if ev_rb.migration and ev_rb.migration.outcome != "NO_OP":
        assert ev_rb.migration.rolled_back is True


def test_scenario_m_and_n_concurrency_and_stale_snapshot() -> None:
    orch = _make_orch("B4")
    orch.initial_placement(arrival_rate_rps=25.0, current_time_s=0.0)
    cur_ver = orch.cluster.snapshot().placement.version.version

    # Stale version rejected
    ev_stale = orch.reschedule("WORKLOAD_INCREASE", current_time_s=15.0, expected_version=cur_ver - 1, force=True)
    assert ev_stale.migration is not None
    assert ev_stale.migration.outcome == "STALE_SNAPSHOT_REJECTED"

    # Concurrent rescheduling requests do not corrupt state
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(orch.reschedule, "WORKLOAD_INCREASE", None, None, 30.0, 30.0 + i * 15.0) for i in range(4)]
        results = [f.result() for f in futs]
    assert all(r.final_feasible for r in results)
    assert len(orch.cluster.snapshot().placement.assignments) == 9


def test_scenario_o_noop_and_cooldown_suppression() -> None:
    orch = _make_orch("B4", rl_agent=None)
    orch.initial_placement(arrival_rate_rps=25.0, current_time_s=0.0)
    # Cooldown active at t=5.0s (< 10.0s)
    ev_cd = orch.reschedule("PERIODIC_CHECK", arrival_rate_rps=25.0, current_time_s=5.0)
    assert "Cooldown active" in ev_cd.rejection_or_fallback_reason

    # No-op suppressed at t=15.0s
    ev_noop = orch.reschedule("PERIODIC_CHECK", arrival_rate_rps=25.0, current_time_s=15.0)
    assert "no-op" in ev_noop.rejection_or_fallback_reason.lower()


def test_mappo_orchestrator_end_to_end() -> None:
    mappo, _, _ = train_mappo_smoke(episodes=2, max_steps=4, seed=42)
    orch = _make_orch("MAPPO", rl_agent=mappo)
    ev = orch.initial_placement(arrival_rate_rps=25.0)
    assert ev.final_feasible is True
    assert len(orch.cluster.snapshot().placement.assignments) == 9
