"""Telemetry collection and chronological dataset construction for XGBoost forecasting."""

from __future__ import annotations

from typing import Callable, Dict, List, Tuple
from pydantic import BaseModel, Field
import simpy

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.infrastructure.cluster_manager import ClusterManager
from simulation.environment.sim_engine import PrismSimulationEngine


class LinkTelemetrySample(BaseModel):
    """Single timestamped telemetry observation for one network link."""

    timestamp_s: float = Field(..., ge=0.0)
    link_id: str = Field(..., min_length=1)
    telemetry_version: int = Field(..., ge=0)
    latency_ms: float = Field(..., ge=0.0)
    available_bandwidth_mbps: float = Field(..., ge=0.0)
    utilization: float = Field(..., ge=0.0, le=1.0)
    queueing_delay_ms: float = Field(..., ge=0.0)
    base_latency_ms: float = Field(..., ge=0.0)
    bandwidth_capacity_mbps: float = Field(..., gt=0.0)
    arrival_rate_rps: float = Field(..., ge=0.0)


def collect_simulation_telemetry(
    cluster: ClusterManager,
    arrival_rate_rps: float,
    duration_s: float,
    sampling_interval_s: float,
    workload_seed: int = 42,
    network_seed: int = 101,
) -> List[LinkTelemetrySample]:
    """Run SimPy simulation and collect time-ordered link telemetry without mutating network state."""
    dag = build_ecommerce_dag()
    engine = PrismSimulationEngine(dag, cluster, workload_seed=workload_seed, network_seed=network_seed)
    samples: List[LinkTelemetrySample] = []
    version = 0

    def _probe():
        nonlocal version
        while engine.env.now <= duration_s + 1e-9:
            version += 1
            for lid, link in cluster.links.items():
                total_lat = link.base_latency_ms + link.queueing_delay_ms
                samples.append(
                    LinkTelemetrySample(
                        timestamp_s=float(engine.env.now),
                        link_id=lid,
                        telemetry_version=version,
                        latency_ms=total_lat,
                        available_bandwidth_mbps=link.available_bandwidth_mbps,
                        utilization=link.utilization,
                        queueing_delay_ms=link.queueing_delay_ms,
                        base_latency_ms=link.base_latency_ms,
                        bandwidth_capacity_mbps=link.bandwidth_capacity_mbps,
                        arrival_rate_rps=arrival_rate_rps,
                    )
                )
            yield engine.env.timeout(sampling_interval_s)

    engine.env.process(_probe())
    engine.run(arrival_rate_rps=arrival_rate_rps, duration_s=duration_s)
    return sorted(samples, key=lambda s: (s.timestamp_s, s.link_id))


def collect_dynamic_simulation_telemetry(
    cluster: ClusterManager,
    arrival_rate_fn: Callable[[float], float],
    duration_s: float,
    sampling_interval_s: float,
    workload_seed: int = 42,
    network_seed: int = 101,
) -> List[LinkTelemetrySample]:
    """Run SimPy simulation with time-varying arrival_rate_fn(t) for dynamic/bursty evaluation."""
    dag = build_ecommerce_dag()
    engine = PrismSimulationEngine(dag, cluster, workload_seed=workload_seed, network_seed=network_seed)
    samples: List[LinkTelemetrySample] = []
    version = 0

    def _probe():
        nonlocal version
        while engine.env.now <= duration_s + 1e-9:
            version += 1
            cur_rate = float(arrival_rate_fn(engine.env.now))
            engine.network.update_offered_traffic(dag, cur_rate)
            for lid, link in cluster.links.items():
                total_lat = link.base_latency_ms + link.queueing_delay_ms
                samples.append(
                    LinkTelemetrySample(
                        timestamp_s=float(engine.env.now),
                        link_id=lid,
                        telemetry_version=version,
                        latency_ms=total_lat,
                        available_bandwidth_mbps=link.available_bandwidth_mbps,
                        utilization=link.utilization,
                        queueing_delay_ms=link.queueing_delay_ms,
                        base_latency_ms=link.base_latency_ms,
                        bandwidth_capacity_mbps=link.bandwidth_capacity_mbps,
                        arrival_rate_rps=cur_rate,
                    )
                )
            yield engine.env.timeout(sampling_interval_s)

    engine.env.process(_probe())
    engine.run(arrival_rate_rps=float(arrival_rate_fn(0.0)), duration_s=duration_s)
    return sorted(samples, key=lambda s: (s.timestamp_s, s.link_id))


def chronological_split(
    records: List[dict],
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    purge_gap_s: float = 0.0,
) -> Tuple[List[dict], List[dict], List[dict]]:
    """Split time-ordered records chronologically with optional purge gap to prevent label leakage."""
    ordered = sorted(records, key=lambda r: (r["timestamp_s"], r["link_id"]))
    n = len(ordered)
    if n == 0:
        return [], [], []
    i_train = int(n * train_ratio)
    i_val = i_train + int(n * val_ratio)
    val_start_ts = ordered[i_train]["timestamp_s"] if i_train < n else float("inf")
    test_start_ts = ordered[i_val]["timestamp_s"] if i_val < n else float("inf")

    train = [r for r in ordered[:i_train] if r.get("target_timestamp_s", r["timestamp_s"]) < val_start_ts - purge_gap_s - 1e-9]
    val = [r for r in ordered[i_train:i_val] if r.get("target_timestamp_s", r["timestamp_s"]) < test_start_ts - purge_gap_s - 1e-9]
    test = ordered[i_val:]
    return train, val, test
