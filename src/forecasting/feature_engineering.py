"""Causal feature engineering for shared multi-link XGBoost forecasting."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Tuple
import numpy as np

from src.forecasting.telemetry_dataset import LinkTelemetrySample


def build_causal_features_for_link(
    history: List[LinkTelemetrySample],
    lag_window: int,
    rolling_window: int,
) -> np.ndarray:
    """Build strictly causal feature vector from observations <= prediction time."""
    if len(history) < lag_window:
        raise ValueError(f"Insufficient history: need {lag_window}, got {len(history)}.")

    # Sort ascending by timestamp to guarantee causal ordering
    hist = sorted(history, key=lambda s: s.timestamp_s)
    cur = hist[-1]

    lat_lags = [hist[-1 - k].latency_ms for k in range(lag_window)]
    bw_lags = [hist[-1 - k].available_bandwidth_mbps for k in range(lag_window)]
    util_lags = [hist[-1 - k].utilization for k in range(lag_window)]
    q_lags = [hist[-1 - k].queueing_delay_ms for k in range(lag_window)]

    win = hist[-min(len(hist), rolling_window):]
    lat_arr = np.array([s.latency_ms for s in win], dtype=float)
    bw_arr = np.array([s.available_bandwidth_mbps for s in win], dtype=float)

    lat_trend = lat_arr[-1] - lat_arr[0]
    bw_trend = bw_arr[-1] - bw_arr[0]

    features = (
        lat_lags
        + bw_lags
        + util_lags
        + q_lags
        + [
            float(np.mean(lat_arr)),
            float(np.std(lat_arr)),
            float(np.mean(bw_arr)),
            float(np.std(bw_arr)),
            float(lat_trend),
            float(bw_trend),
            cur.base_latency_ms,
            cur.bandwidth_capacity_mbps,
            cur.arrival_rate_rps,
        ]
    )
    return np.array(features, dtype=float)


def build_supervised_dataset(
    samples: List[LinkTelemetrySample],
    horizon_steps: int,
    lag_window: int,
    rolling_window: int,
) -> List[dict]:
    """Construct supervised (X, y_lat, y_bw, last_lat, last_bw) records without future leakage."""
    by_link: Dict[str, List[LinkTelemetrySample]] = defaultdict(list)
    for s in sorted(samples, key=lambda x: x.timestamp_s):
        by_link[s.link_id].append(s)

    records: List[dict] = []
    for lid, link_samples in by_link.items():
        for idx in range(lag_window - 1, len(link_samples) - horizon_steps):
            hist = link_samples[: idx + 1]
            target = link_samples[idx + horizon_steps]
            x_vec = build_causal_features_for_link(hist, lag_window=lag_window, rolling_window=rolling_window)
            records.append(
                {
                    "timestamp_s": link_samples[idx].timestamp_s,
                    "target_timestamp_s": target.timestamp_s,
                    "link_id": lid,
                    "features": x_vec,
                    "y_latency_ms": target.latency_ms,
                    "y_avail_bw_mbps": target.available_bandwidth_mbps,
                    "last_latency_ms": link_samples[idx].latency_ms,
                    "last_avail_bw_mbps": link_samples[idx].available_bandwidth_mbps,
                }
            )
    return sorted(records, key=lambda r: (r["timestamp_s"], r["link_id"]))
