"""Evaluation of SharedNetworkXGBModel against persistence baselines."""

from __future__ import annotations

import time
from typing import Dict, List
import numpy as np

from src.forecasting.model import SharedNetworkXGBModel


def compute_mae_rmse(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Compute MAE and RMSE."""
    err = y_true - y_pred
    return {
        "mae": float(np.mean(np.abs(err))),
        "rmse": float(np.sqrt(np.mean(err ** 2))),
    }


def evaluate_forecaster(model: SharedNetworkXGBModel, test_records: List[dict]) -> Dict[str, object]:
    """Evaluate XGBoost vs. last-observation persistence baselines on held-out test records."""
    if not test_records:
        raise ValueError("Test record set is empty.")

    X_test = np.vstack([r["features"] for r in test_records])
    y_lat = np.array([r["y_latency_ms"] for r in test_records], dtype=float)
    y_bw = np.array([r["y_avail_bw_mbps"] for r in test_records], dtype=float)
    pers_lat = np.array([r["last_latency_ms"] for r in test_records], dtype=float)
    pers_bw = np.array([r["last_avail_bw_mbps"] for r in test_records], dtype=float)

    t0 = time.perf_counter()
    pred_lat, pred_bw = model.predict(X_test)
    total_infer_ms = (time.perf_counter() - t0) * 1000.0

    return {
        "sample_count": len(test_records),
        "time_range_s": [test_records[0]["timestamp_s"], test_records[-1]["timestamp_s"]],
        "inference_latency_ms_total": total_infer_ms,
        "inference_latency_ms_per_sample": total_infer_ms / len(test_records),
        "xgboost_latency": compute_mae_rmse(y_lat, pred_lat),
        "persistence_latency": compute_mae_rmse(y_lat, pers_lat),
        "xgboost_bandwidth": compute_mae_rmse(y_bw, pred_bw),
        "persistence_bandwidth": compute_mae_rmse(y_bw, pers_bw),
    }


def select_best_predictors(model: SharedNetworkXGBModel, val_records: List[dict]) -> Dict[str, str]:
    """Select best predictor per target ('xgboost' or 'persistence') using validation MAE."""
    val_res = evaluate_forecaster(model, val_records)
    lat_choice = (
        "xgboost"
        if val_res["xgboost_latency"]["mae"] <= val_res["persistence_latency"]["mae"]
        else "persistence"
    )
    bw_choice = (
        "xgboost"
        if val_res["xgboost_bandwidth"]["mae"] <= val_res["persistence_bandwidth"]["mae"]
        else "persistence"
    )
    return {"latency": lat_choice, "bandwidth": bw_choice}
