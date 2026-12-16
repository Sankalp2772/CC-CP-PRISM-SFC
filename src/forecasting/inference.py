"""Forecast inference output contract and conservative stale/failure fallback."""

from __future__ import annotations

from typing import List, Literal
from pydantic import BaseModel, Field

from src.forecasting.feature_engineering import build_causal_features_for_link
from src.forecasting.model import SharedNetworkXGBModel
from src.forecasting.telemetry_dataset import LinkTelemetrySample


class NetworkForecastResult(BaseModel):
    """Structured network forecast output contract."""

    link_id: str
    predicted_latency_ms: float = Field(..., ge=0.0)
    predicted_available_bandwidth_mbps: float = Field(..., ge=0.0)
    prediction_timestamp_s: float = Field(..., ge=0.0)
    target_timestamp_s: float = Field(..., ge=0.0)
    horizon_s: float = Field(..., gt=0.0)
    model_version: str
    telemetry_version: int
    status: Literal["VALID", "STALE_FALLBACK", "MISSING_FALLBACK", "ERROR_FALLBACK"]


def infer_link_forecast(
    link_id: str,
    history: List[LinkTelemetrySample],
    current_time_s: float,
    horizon_s: float,
    lag_window: int,
    rolling_window: int,
    staleness_threshold_s: float,
    model: SharedNetworkXGBModel | None,
    fallback_latency_ms: float = 20.0,
    fallback_bw_mbps: float = 100.0,
) -> NetworkForecastResult:
    """Run causal XGBoost inference with conservative fallback on missing/stale/error."""
    if not history or len(history) < lag_window:
        last = history[-1] if history else None
        return NetworkForecastResult(
            link_id=link_id,
            predicted_latency_ms=last.latency_ms if last else fallback_latency_ms,
            predicted_available_bandwidth_mbps=last.available_bandwidth_mbps if last else fallback_bw_mbps,
            prediction_timestamp_s=current_time_s,
            target_timestamp_s=current_time_s + horizon_s,
            horizon_s=horizon_s,
            model_version=model.model_version if model else "fallback",
            telemetry_version=last.telemetry_version if last else 0,
            status="MISSING_FALLBACK",
        )

    latest = max(history, key=lambda s: s.timestamp_s)
    if (current_time_s - latest.timestamp_s) > staleness_threshold_s:
        return NetworkForecastResult(
            link_id=link_id,
            predicted_latency_ms=max(latest.latency_ms, fallback_latency_ms),
            predicted_available_bandwidth_mbps=min(latest.available_bandwidth_mbps, fallback_bw_mbps),
            prediction_timestamp_s=current_time_s,
            target_timestamp_s=current_time_s + horizon_s,
            horizon_s=horizon_s,
            model_version=model.model_version if model else "fallback",
            telemetry_version=latest.telemetry_version,
            status="STALE_FALLBACK",
        )

    if model is None or not model.is_trained:
        return NetworkForecastResult(
            link_id=link_id,
            predicted_latency_ms=latest.latency_ms,
            predicted_available_bandwidth_mbps=latest.available_bandwidth_mbps,
            prediction_timestamp_s=current_time_s,
            target_timestamp_s=current_time_s + horizon_s,
            horizon_s=horizon_s,
            model_version="untrained-fallback",
            telemetry_version=latest.telemetry_version,
            status="ERROR_FALLBACK",
        )

    try:
        x_vec = build_causal_features_for_link(history, lag_window=lag_window, rolling_window=rolling_window)
        pred_lat, pred_bw = model.predict(x_vec.reshape(1, -1))
        return NetworkForecastResult(
            link_id=link_id,
            predicted_latency_ms=float(pred_lat[0]),
            predicted_available_bandwidth_mbps=float(pred_bw[0]),
            prediction_timestamp_s=current_time_s,
            target_timestamp_s=current_time_s + horizon_s,
            horizon_s=horizon_s,
            model_version=model.model_version,
            telemetry_version=latest.telemetry_version,
            status="VALID",
        )
    except Exception:
        return NetworkForecastResult(
            link_id=link_id,
            predicted_latency_ms=latest.latency_ms,
            predicted_available_bandwidth_mbps=latest.available_bandwidth_mbps,
            prediction_timestamp_s=current_time_s,
            target_timestamp_s=current_time_s + horizon_s,
            horizon_s=horizon_s,
            model_version=model.model_version,
            telemetry_version=latest.telemetry_version,
            status="ERROR_FALLBACK",
        )
