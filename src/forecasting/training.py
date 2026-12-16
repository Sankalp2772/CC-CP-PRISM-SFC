"""Chronological training pipeline for SharedNetworkXGBModel."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np
import yaml

from src.forecasting.feature_engineering import build_supervised_dataset
from src.forecasting.model import SharedNetworkXGBModel
from src.forecasting.telemetry_dataset import LinkTelemetrySample, chronological_split


def train_xgboost_forecaster(
    samples: List[LinkTelemetrySample],
    config_path: str | Path,
) -> Tuple[SharedNetworkXGBModel, Dict[str, List[dict]]]:
    """Train SharedNetworkXGBModel using strict chronological train/val/test splits."""
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    records = build_supervised_dataset(
        samples=samples,
        horizon_steps=cfg["horizon_steps"],
        lag_window=cfg["lag_window"],
        rolling_window=cfg["rolling_window"],
    )
    train_rec, val_rec, test_rec = chronological_split(
        records,
        train_ratio=cfg["split_ratios"]["train"],
        val_ratio=cfg["split_ratios"]["val"],
    )
    if not train_rec:
        raise ValueError("Insufficient telemetry samples to form a non-empty training set.")

    X_train = np.vstack([r["features"] for r in train_rec])
    y_lat_train = np.array([r["y_latency_ms"] for r in train_rec], dtype=float)
    y_bw_train = np.array([r["y_avail_bw_mbps"] for r in train_rec], dtype=float)

    model = SharedNetworkXGBModel(params=cfg.get("xgboost_params"), seed=cfg["seed"])
    model.fit(X_train, y_lat_train, y_bw_train)
    return model, {"train": train_rec, "val": val_rec, "test": test_rec}
