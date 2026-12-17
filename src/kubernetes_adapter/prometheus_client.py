"""Prometheus HTTP API client for real-cluster network telemetry."""

from __future__ import annotations

import time
from typing import Dict
import httpx

from src.infrastructure.models import NetworkTelemetry


class PrometheusTelemetryClient:
    """Queries Prometheus /api/v1/query for link latency and bandwidth metrics."""

    def __init__(self, endpoint: str, timeout_s: float = 5.0) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.timeout_s = timeout_s

    def check_health(self) -> tuple[bool, str]:
        if not self.endpoint:
            return False, "No Prometheus endpoint configured."
        try:
            resp = httpx.get(f"{self.endpoint}/-/healthy", timeout=self.timeout_s)
            if resp.status_code == 200:
                return True, "Prometheus healthy."
            return False, f"Prometheus returned HTTP {resp.status_code}."
        except Exception as exc:
            return False, f"Prometheus unreachable: {type(exc).__name__}"

    def query_scalar(self, promql: str) -> float | None:
        """Execute an instant PromQL query and return the first scalar float, or None."""
        if not self.endpoint:
            return None
        try:
            resp = httpx.get(
                f"{self.endpoint}/api/v1/query",
                params={"query": promql},
                timeout=self.timeout_s,
            )
            resp.raise_for_status()
            data = resp.json()
            results = data.get("data", {}).get("result", [])
            if not results:
                return None
            return float(results[0]["value"][1])
        except Exception:
            return None

    def fetch_link_telemetry(self, link_ids: list[str], capacity_mbps: float = 1000.0) -> Dict[str, NetworkTelemetry]:
        """Fetch observed latency and bandwidth per link; omits links with missing metrics."""
        now = time.time()
        out: Dict[str, NetworkTelemetry] = {}
        for lid in link_ids:
            lat = self.query_scalar(f'prism_link_latency_ms{{link_id="{lid}"}}')
            used_bw = self.query_scalar(f'prism_link_used_bandwidth_mbps{{link_id="{lid}"}}')
            if lat is None or used_bw is None:
                continue
            avail = max(0.0, capacity_mbps - used_bw)
            out[lid] = NetworkTelemetry(
                link_id=lid,
                timestamp_s=now,
                observed_latency_ms=lat,
                available_bandwidth_mbps=avail,
                utilization=min(1.0, used_bw / max(1e-6, capacity_mbps)),
                queueing_delay_ms=0.0,
                is_available=True,
                telemetry_version=1,
            )
        return out
