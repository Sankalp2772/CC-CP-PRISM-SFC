"""High-level forecasting service integrating telemetry history and XGBoost inference."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List

from src.forecasting.inference import NetworkForecastResult, infer_link_forecast
from src.forecasting.model import SharedNetworkXGBModel
from src.forecasting.telemetry_dataset import LinkTelemetrySample


class ForecastService:
    """Maintains per-link telemetry history and serves NetworkForecastResult snapshots."""

    def __init__(
        self,
        model: SharedNetworkXGBModel | None,
        horizon_s: float = 1.0,
        lag_window: int = 3,
        rolling_window: int = 4,
        staleness_threshold_s: float = 2.0,
    ) -> None:
        self.model = model
        self.horizon_s = horizon_s
        self.lag_window = lag_window
        self.rolling_window = rolling_window
        self.staleness_threshold_s = staleness_threshold_s
        self._history: Dict[str, List[LinkTelemetrySample]] = defaultdict(list)

    def ingest(self, sample: LinkTelemetrySample) -> None:
        """Ingest a new telemetry observation without mutating simulation state."""
        self._history[sample.link_id].append(sample)

    def forecast_all(self, link_ids: List[str], current_time_s: float) -> Dict[str, NetworkForecastResult]:
        """Return forecasts for all requested links."""
        return {
            lid: infer_link_forecast(
                link_id=lid,
                history=self._history.get(lid, []),
                current_time_s=current_time_s,
                horizon_s=self.horizon_s,
                lag_window=self.lag_window,
                rolling_window=self.rolling_window,
                staleness_threshold_s=self.staleness_threshold_s,
                model=self.model,
            )
            for lid in link_ids
        }
