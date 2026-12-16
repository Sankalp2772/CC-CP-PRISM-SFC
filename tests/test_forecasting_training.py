"""Unit tests for XGBoost training reproducibility, save/load, and evaluation."""

from __future__ import annotations

from pathlib import Path
import numpy as np

from src.forecasting.evaluation import evaluate_forecaster, select_best_predictors
from src.forecasting.model import SharedNetworkXGBModel
from src.forecasting.telemetry_dataset import collect_dynamic_simulation_telemetry
from src.forecasting.training import train_xgboost_forecaster
from src.infrastructure.cluster_manager import ClusterManager
from src.application_model.ecommerce_dag import build_ecommerce_dag
from tests.test_forecasting_features import _make_samples

CFG_PATH = Path(__file__).resolve().parent.parent / "configs" / "forecasting.yaml"


def test_training_reproducibility_and_save_load(tmp_path: Path) -> None:
    samples = _make_samples(30)
    m1, splits1 = train_xgboost_forecaster(samples, CFG_PATH)
    m2, _ = train_xgboost_forecaster(samples, CFG_PATH)

    X_test = np.vstack([r["features"] for r in splits1["test"]])
    lat1, bw1 = m1.predict(X_test)
    lat2, bw2 = m2.predict(X_test)
    assert np.allclose(lat1, lat2)
    assert np.allclose(bw1, bw2)

    saved_dir = m1.save(tmp_path / "xgb_model")
    loaded = SharedNetworkXGBModel.load(saved_dir)
    lat_l, bw_l = loaded.predict(X_test)
    assert np.allclose(lat1, lat_l)
    assert np.allclose(bw1, bw_l)


def test_evaluation_vs_persistence_metrics() -> None:
    samples = _make_samples(30)
    model, splits = train_xgboost_forecaster(samples, CFG_PATH)
    metrics = evaluate_forecaster(model, splits["test"])
    assert metrics["sample_count"] == len(splits["test"])
    assert metrics["xgboost_latency"]["mae"] >= 0.0
    assert metrics["persistence_bandwidth"]["rmse"] >= 0.0
    assert metrics["inference_latency_ms_per_sample"] >= 0.0

    selection = select_best_predictors(model, splits["val"])
    assert selection["latency"] in {"xgboost", "persistence"}
    assert selection["bandwidth"] in {"xgboost", "persistence"}


def test_dynamic_bursty_telemetry_generation() -> None:
    scenario_cfg = Path(__file__).resolve().parent.parent / "configs" / "default_scenario.yaml"
    cluster = ClusterManager.from_yaml(scenario_cfg)
    dag = build_ecommerce_dag()
    cluster.apply_placement({
        "api-gateway": "edge-node-01", "authentication": "edge-node-01",
        "product-catalogue": "edge-node-02", "shopping-cart": "edge-node-02",
        "order-management": "edge-node-03", "inventory": "edge-node-03",
        "payment-processing": "edge-node-04", "fraud-detection": "edge-node-04",
        "notification": "edge-node-05",
    }, dag)
    samples = collect_dynamic_simulation_telemetry(
        cluster=cluster,
        arrival_rate_fn=lambda t: 100.0 if 2.0 <= t <= 4.0 else 15.0,
        duration_s=6.0,
        sampling_interval_s=0.5,
        workload_seed=42,
        network_seed=101,
    )
    bws = {s.available_bandwidth_mbps for s in samples if s.link_id == "link-1-2"}
    assert len(bws) > 1
