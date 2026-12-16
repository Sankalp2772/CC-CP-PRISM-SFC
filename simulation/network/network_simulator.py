"""SimPy-based network simulation with bandwidth accounting, queueing delay, and link failures."""

from __future__ import annotations

from typing import Dict
import simpy

from src.application_model.ecommerce_dag import compute_edge_rates
from src.application_model.models import ApplicationDAG
from src.infrastructure.cluster_manager import ClusterManager


class NetworkSimulator:
    """Simulates inter-node link bandwidth, SimPy queueing delay, and link failures."""

    def __init__(self, env: simpy.Environment, cluster: ClusterManager) -> None:
        self.env = env
        self.cluster = cluster
        # Per-link SimPy Resource (capacity=1) modeling serialization/queueing under load
        self.link_queues: Dict[str, simpy.Resource] = {
            lid: simpy.Resource(env, capacity=1) for lid in cluster.links
        }

    def update_offered_traffic(self, dag: ApplicationDAG, arrival_rate_rps: float) -> None:
        """Aggregate candidate/active edge traffic onto shared links without double-counting."""
        for link in self.cluster.links.values():
            link.offered_traffic_mbps = 0.0

        edge_rates = compute_edge_rates(dag, arrival_rate_rps)
        assignments = self.cluster.placement.assignments
        for eid, edge in dag.edges.items():
            if edge.source_ms not in assignments or edge.target_ms not in assignments:
                continue
            u = assignments[edge.source_ms]
            v = assignments[edge.target_ms]
            if u == v:
                continue
            bw_mbps = edge_rates[eid] * edge.payload_mb
            for lid in self.cluster.get_path_links(u, v):
                self.cluster.links[lid].offered_traffic_mbps += bw_mbps

    def set_link_availability(self, link_id: str, available: bool) -> None:
        """Trigger link failure (available=False) or recovery (available=True)."""
        if link_id not in self.cluster.links:
            raise ValueError(f"Unknown link_id: {link_id}")
        self.cluster.links[link_id].available = available

    def transmit(self, u: str, v: str, payload_mb: float):
        """SimPy generator simulating inter-node transmission, propagation, and queueing delay."""
        if u == v:
            return 0.0
        path_links = self.cluster.get_path_links(u, v)
        if not path_links:
            raise RuntimeError(f"No available path between {u} and {v}.")

        total_delay_ms = 0.0
        for lid in path_links:
            link = self.cluster.links[lid]
            if not link.available:
                raise RuntimeError(f"Link {lid} is down during transmission.")
            # Transmission time in ms; if overloaded (avail == 0), use minimal residual rate
            eff_bw = max(link.available_bandwidth_mbps, 1e-3)
            tx_ms = (payload_mb / eff_bw) * 1000.0
            t_req = self.env.now
            with self.link_queues[lid].request() as req:
                yield req
                q_delay_ms = (self.env.now - t_req) * 1000.0
                link.queueing_delay_ms = q_delay_ms
                yield self.env.timeout((link.base_latency_ms + tx_ms) / 1000.0)
                total_delay_ms += link.base_latency_ms + tx_ms + q_delay_ms
        return total_delay_ms
