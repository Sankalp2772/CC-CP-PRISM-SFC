"""Integration tests: SimPy telemetry -> feature engineering -> XGBoost -> ForecastService."""

from __future__ import annotations

from pathlib import Path

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.forecasting.forecast_service import ForecastService
from src.forecasting.telemetry_dataset import collect_simulation_telemetry
from src.forecasting.training import train_xgboost_forecaster
from src.infrastructure.cluster_manager import ClusterManager

SCENARIO_CFG = Path(__file__).resolve().parent.parent / "configs" / "default_scenario.yaml"
FORECAST_CFG = Path(__file__).resolve().parent.parent / "configs" / "forecasting.yaml"


def test_simpy_to_xgboost_forecast_integration_no_state_mutation() -> None:
    cluster = ClusterManager.from_yaml(SCENARIO_CFG)
    dag = build_ecommerce_dag()
    placement = {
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
    cluster.apply_placement(placement, dag)

    samples = collect_simulation_telemetry(
        cluster=cluster,
        arrival_rate_rps=25.0,
        duration_s=10.0,
        sampling_interval_s=0.5,
        workload_seed=42,
        network_seed=101,
    )
    assert len(samples) > 0

    model, _ = train_xgboost_forecaster(samples, FORECAST_CFG)
    service = ForecastService(model=model, horizon_s=1.0, lag_window=3, rolling_window=4, staleness_threshold_s=2.0)

    before_snap = cluster.snapshot()
    for s in samples:
        service.ingest(s)
    forecasts = service.forecast_all(list(cluster.links.keys()), current_time_s=samples[-1].timestamp_s)
    after_snap = cluster.snapshot()

    assert len(forecasts) == len(cluster.links)
    assert any(f.status == "VALID" for f in forecasts.values())
    assert before_snap.state_version == after_snap.state_version
