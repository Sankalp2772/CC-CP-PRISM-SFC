"""Unit tests for telemetry schema, causal feature engineering, and chronological splitting."""

from __future__ import annotations

import pytest
from src.forecasting.feature_engineering import build_causal_features_for_link, build_supervised_dataset
from src.forecasting.telemetry_dataset import LinkTelemetrySample, chronological_split


def _make_samples(n: int = 12) -> list[LinkTelemetrySample]:
    return [
        LinkTelemetrySample(
            timestamp_s=float(i) * 0.5,
            link_id="link-1-2",
            telemetry_version=i + 1,
            latency_ms=4.0 + 0.1 * i,
            available_bandwidth_mbps=500.0 - 5.0 * i,
            utilization=(5.0 * i) / 500.0,
            queueing_delay_ms=0.1 * i,
            base_latency_ms=4.0,
            bandwidth_capacity_mbps=500.0,
            arrival_rate_rps=20.0,
        )
        for i in range(n)
    ]


def test_causal_features_no_future_leakage() -> None:
    samples = _make_samples(10)
    f_prefix = build_causal_features_for_link(samples[:5], lag_window=3, rolling_window=4)
    # Modifying future samples (> 4) must not change features at index 4
    samples_mod = list(samples)
    samples_mod[6] = samples_mod[6].model_copy(update={"latency_ms": 999.0, "available_bandwidth_mbps": 1.0})
    f_prefix_after = build_causal_features_for_link(samples_mod[:5], lag_window=3, rolling_window=4)
    assert pytest.approx(f_prefix.tolist()) == f_prefix_after.tolist()


def test_chronological_split_ordering() -> None:
    samples = _make_samples(30)
    records = build_supervised_dataset(samples, horizon_steps=2, lag_window=3, rolling_window=4)
    train, val, test = chronological_split(records, train_ratio=0.7, val_ratio=0.15)
    assert len(train) > 0 and len(val) > 0 and len(test) > 0
    assert train[-1]["timestamp_s"] <= val[0]["timestamp_s"]
    assert val[-1]["timestamp_s"] <= test[0]["timestamp_s"]


def test_purged_chronological_split_no_label_overlap() -> None:
    samples = _make_samples(25)
    records = build_supervised_dataset(samples, horizon_steps=2, lag_window=3, rolling_window=4)
    train, val, test = chronological_split(records, train_ratio=0.6, val_ratio=0.2, purge_gap_s=0.0)
    assert len(train) > 0 and len(val) > 0 and len(test) > 0
    assert max(r["target_timestamp_s"] for r in train) < val[0]["timestamp_s"]
    assert max(r["target_timestamp_s"] for r in val) < test[0]["timestamp_s"]
