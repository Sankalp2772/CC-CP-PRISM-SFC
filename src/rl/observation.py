"""Observation and centralized global state builder from immutable snapshots (no future leakage)."""

from __future__ import annotations

from typing import Dict, List
import numpy as np

from src.application_model.models import ApplicationDAG
from src.forecasting.inference import NetworkForecastResult
from src.infrastructure.models import InfrastructureSnapshot, NetworkTelemetry


def build_global_state(
    dag: ApplicationDAG,
    snapshot: InfrastructureSnapshot,
    telemetry: Dict[str, NetworkTelemetry],
    forecasts: Dict[str, NetworkForecastResult],
    arrival_rate_rps: float,
    current_time_s: float,
) -> np.ndarray:
    """Build deterministic global state vector from immutable snapshot and causal telemetry/forecasts."""
    node_ids = sorted(snapshot.nodes.keys())
    link_ids = sorted(snapshot.links.keys())
    ms_ids = sorted(dag.microservices.keys())

    feats: List[float] = []
    # Node features: cpu_avail_ratio, mem_avail_ratio, speed_factor, available
    for nid in node_ids:
        n = snapshot.nodes[nid]
        feats.append(n.cpu_available_vcpu / max(1e-6, n.cpu_capacity_vcpu))
        feats.append(n.memory_available_mb / max(1e-6, n.memory_capacity_mb))
        feats.append(n.speed_factor / 2.0)
        feats.append(1.0 if n.available else 0.0)

    # Link features: obs_lat, pred_lat, avail_bw_ratio, util, q_delay, forecast_valid
    for lid in link_ids:
        link = snapshot.links[lid]
        t = telemetry.get(lid)
        f = forecasts.get(lid)
        obs_lat = t.observed_latency_ms if t else link.base_latency_ms
        pred_lat = f.predicted_latency_ms if (f and f.status == "VALID") else obs_lat
        avail_bw = t.available_bandwidth_mbps if t else (link.bandwidth_capacity_mbps - link.offered_traffic_mbps)
        util = t.utilization if t else (link.offered_traffic_mbps / max(1e-6, link.bandwidth_capacity_mbps))
        q_delay = t.queueing_delay_ms if t else link.queueing_delay_ms
        f_valid = 1.0 if (f and f.status == "VALID" and f.prediction_timestamp_s <= current_time_s) else 0.0
        feats.extend([
            obs_lat / 50.0,
            pred_lat / 50.0,
            avail_bw / max(1e-6, link.bandwidth_capacity_mbps),
            util,
            q_delay / 50.0,
            f_valid,
        ])

    # Workload & current placement encoding
    feats.append(arrival_rate_rps / 100.0)
    node_idx = {nid: idx for idx, nid in enumerate(node_ids)}
    for ms_id in ms_ids:
        placed = snapshot.placement.assignments.get(ms_id)
        feats.append((node_idx[placed] + 1) / float(len(node_ids)) if placed in node_idx else 0.0)

    return np.asarray(feats, dtype=np.float32)


def build_agent_observations(
    global_state: np.ndarray,
    dag: ApplicationDAG,
    snapshot: InfrastructureSnapshot,
) -> np.ndarray:
    """Build per-agent observation matrix of shape (num_agents, obs_dim) combining global state + local demand."""
    ms_ids = sorted(dag.microservices.keys())
    obs_list: List[np.ndarray] = []
    for ms_id in ms_ids:
        ms = dag.microservices[ms_id]
        local = np.asarray(
            [
                ms.demand.cpu_vcpu / 4.0,
                ms.demand.memory_mb / 2048.0,
                ms.base_processing_ms / 20.0,
                1.0 if ms.stateless else 0.0,
            ],
            dtype=np.float32,
        )
        obs_list.append(np.concatenate([global_state, local]))
    return np.stack(obs_list, axis=0)
