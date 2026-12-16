"""Unit tests for inference schema, missing/stale telemetry, unknown links, and error fallback."""

from __future__ import annotations

from src.forecasting.inference import infer_link_forecast
from src.forecasting.model import SharedNetworkXGBModel
from tests.test_forecasting_features import _make_samples


def test_missing_and_unknown_link_fallback() -> None:
    res = infer_link_forecast(
        link_id="unknown-link",
        history=[],
        current_time_s=5.0,
        horizon_s=1.0,
        lag_window=3,
        rolling_window=4,
        staleness_threshold_s=2.0,
        model=None,
    )
    assert res.status == "MISSING_FALLBACK"
    assert res.predicted_latency_ms >= 0.0
    assert res.predicted_available_bandwidth_mbps >= 0.0


def test_stale_telemetry_fallback() -> None:
    samples = _make_samples(5)  # latest timestamp_s = 2.0
    res = infer_link_forecast(
        link_id="link-1-2",
        history=samples,
        current_time_s=10.0,  # age = 8.0 > 2.0
        horizon_s=1.0,
        lag_window=3,
        rolling_window=4,
        staleness_threshold_s=2.0,
        model=None,
    )
    assert res.status == "STALE_FALLBACK"


def test_untrained_model_error_fallback() -> None:
    samples = _make_samples(5)
    untrained = SharedNetworkXGBModel()
    res = infer_link_forecast(
        link_id="link-1-2",
        history=samples,
        current_time_s=2.5,
        horizon_s=1.0,
        lag_window=3,
        rolling_window=4,
        staleness_threshold_s=2.0,
        model=untrained,
    )
    assert res.status == "ERROR_FALLBACK"
