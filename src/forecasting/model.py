"""Shared multi-link XGBoost dual-regressor model for latency and available bandwidth."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Tuple
import numpy as np
import xgboost as xgb


class SharedNetworkXGBModel:
    """Shared XGBoost model predicting inter-node latency (ms) and available bandwidth (Mbps)."""

    def __init__(self, params: Dict[str, Any] | None = None, seed: int = 42, model_version: str = "xgb-v0.1.0") -> None:
        self.num_boost_round = int((params or {}).get("n_estimators", 60))
        self.xgb_params: Dict[str, Any] = {
            "objective": "reg:squarederror",
            "max_depth": int((params or {}).get("max_depth", 4)),
            "learning_rate": float((params or {}).get("learning_rate", 0.1)),
            "subsample": float((params or {}).get("subsample", 0.9)),
            "colsample_bytree": float((params or {}).get("colsample_bytree", 0.9)),
            "seed": seed,
            "nthread": 1,
        }
        self.model_version = model_version
        self.seed = seed
        self.latency_model: xgb.Booster | None = None
        self.bandwidth_model: xgb.Booster | None = None
        self.is_trained = False

    def fit(self, X: np.ndarray, y_lat: np.ndarray, y_bw: np.ndarray) -> None:
        """Fit separate XGBoost boosters for latency and available bandwidth."""
        d_lat = xgb.DMatrix(X, label=y_lat)
        d_bw = xgb.DMatrix(X, label=y_bw)
        self.latency_model = xgb.train(self.xgb_params, d_lat, num_boost_round=self.num_boost_round)
        self.bandwidth_model = xgb.train(self.xgb_params, d_bw, num_boost_round=self.num_boost_round)
        self.is_trained = True

    def predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Predict latency (ms >= 0) and available bandwidth (Mbps >= 0)."""
        if not self.is_trained or self.latency_model is None or self.bandwidth_model is None:
            raise RuntimeError("SharedNetworkXGBModel must be trained before calling predict().")
        d_x = xgb.DMatrix(X)
        pred_lat = np.clip(self.latency_model.predict(d_x), 0.0, None)
        pred_bw = np.clip(self.bandwidth_model.predict(d_x), 0.0, None)
        return pred_lat, pred_bw

    def save(self, artifact_dir: str | Path) -> Path:
        """Persist models and metadata to artifact_dir."""
        if not self.is_trained or self.latency_model is None or self.bandwidth_model is None:
            raise RuntimeError("Cannot save untrained SharedNetworkXGBModel.")
        out = Path(artifact_dir)
        out.mkdir(parents=True, exist_ok=True)
        self.latency_model.save_model(str(out / "latency_xgb.json"))
        self.bandwidth_model.save_model(str(out / "bandwidth_xgb.json"))
        meta = {"model_version": self.model_version, "seed": self.seed, "num_boost_round": self.num_boost_round}
        (out / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        return out

    @classmethod
    def load(cls, artifact_dir: str | Path) -> "SharedNetworkXGBModel":
        """Load persisted XGBoost models and metadata."""
        src = Path(artifact_dir)
        meta_path = src / "metadata.json"
        if not meta_path.exists():
            raise FileNotFoundError(f"Invalid model directory: missing {meta_path}")
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        inst = cls(seed=meta["seed"], model_version=meta["model_version"])
        inst.num_boost_round = meta.get("num_boost_round", 60)
        inst.latency_model = xgb.Booster()
        inst.latency_model.load_model(str(src / "latency_xgb.json"))
        inst.bandwidth_model = xgb.Booster()
        inst.bandwidth_model.load_model(str(src / "bandwidth_xgb.json"))
        inst.is_trained = True
        return inst
