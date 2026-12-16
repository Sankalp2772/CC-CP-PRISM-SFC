"""Single-cluster Kubernetes edge infrastructure and placement state manager."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple
import networkx as nx
import yaml

from src.application_model.models import ApplicationDAG
from src.infrastructure.models import (
    EdgeNode,
    InfrastructureSnapshot,
    NetworkLink,
    Placement,
    PlacementVersion,
)


class ClusterManager:
    """Manages heterogeneous edge worker nodes, NetworkX topology, and pod placements."""

    def __init__(self, nodes: List[EdgeNode], links: List[NetworkLink]) -> None:
        self.nodes: Dict[str, EdgeNode] = {n.node_id: n.model_copy(deep=True) for n in nodes}
        self.links: Dict[str, NetworkLink] = {l.link_id: l.model_copy(deep=True) for l in links}
        self.placement = Placement()
        self.state_version: int = 0
        self.topology = nx.Graph()
        for n in self.nodes.values():
            self.topology.add_node(n.node_id)
        for l in self.links.values():
            self.topology.add_edge(l.source_node, l.target_node, link_id=l.link_id, weight=l.base_latency_ms)
        self._shortest_paths: Dict[Tuple[str, str], List[str]] = {}
        self._precompute_paths()

    @classmethod
    def from_yaml(cls, config_path: str | Path) -> "ClusterManager":
        """Load cluster nodes and links from a YAML scenario config."""
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        nodes = [
            EdgeNode(
                node_id=n["node_id"],
                cpu_capacity_vcpu=n["cpu_capacity_vcpu"],
                memory_capacity_mb=n["memory_capacity_mb"],
                cpu_available_vcpu=n["cpu_capacity_vcpu"],
                memory_available_mb=n["memory_capacity_mb"],
                speed_factor=n.get("speed_factor", 1.0),
            )
            for n in cfg["nodes"]
        ]
        links = [NetworkLink(**l) for l in cfg["links"]]
        return cls(nodes=nodes, links=links)

    def _precompute_paths(self) -> None:
        """Precompute shortest-latency link ID paths P(u, v) for all node pairs."""
        self._shortest_paths.clear()
        for u in self.nodes:
            for v in self.nodes:
                if u == v:
                    self._shortest_paths[(u, v)] = []
                elif nx.has_path(self.topology, u, v):
                    node_path = nx.shortest_path(self.topology, u, v, weight="weight")
                    link_ids = [
                        self.topology[node_path[k]][node_path[k + 1]]["link_id"]
                        for k in range(len(node_path) - 1)
                    ]
                    self._shortest_paths[(u, v)] = link_ids

    def get_path_links(self, u: str, v: str) -> List[str]:
        """Return precomputed list of link IDs between nodes u and v."""
        return list(self._shortest_paths.get((u, v), []))

    def set_node_availability(self, node_id: str, available: bool) -> None:
        """Set worker node availability (e.g., node failure or recovery)."""
        if node_id not in self.nodes:
            raise ValueError(f"Unknown node: {node_id}")
        self.nodes[node_id].available = available

    def apply_placement(self, assignments: Dict[str, str], dag: ApplicationDAG, timestamp_s: float = 0.0) -> None:
        """Atomically validate and commit pod placements; failed commits leave state untouched."""
        staged_cpu = {nid: n.cpu_capacity_vcpu for nid, n in self.nodes.items()}
        staged_mem = {nid: n.memory_capacity_mb for nid, n in self.nodes.items()}

        for ms_id, node_id in assignments.items():
            if ms_id not in dag.microservices:
                raise ValueError(f"Unknown microservice: {ms_id}")
            if node_id not in self.nodes:
                raise ValueError(f"Unknown node: {node_id}")
            node = self.nodes[node_id]
            if not node.available:
                raise ValueError(f"Node {node_id} is unavailable.")
            demand = dag.microservices[ms_id].demand
            if staged_cpu[node_id] + 1e-9 < demand.cpu_vcpu or staged_mem[node_id] < demand.memory_mb:
                raise ValueError(f"Insufficient resources on {node_id} for {ms_id}.")
            staged_cpu[node_id] -= demand.cpu_vcpu
            staged_mem[node_id] -= demand.memory_mb

        for nid, node in self.nodes.items():
            node.cpu_available_vcpu = staged_cpu[nid]
            node.memory_available_mb = staged_mem[nid]

        self.state_version += 1
        self.placement = Placement(
            assignments=dict(assignments),
            version=PlacementVersion(version=self.state_version, timestamp_s=timestamp_s),
        )

    def snapshot(self, timestamp_s: float = 0.0) -> InfrastructureSnapshot:
        """Return an immutable point-in-time InfrastructureSnapshot."""
        return InfrastructureSnapshot(
            nodes={k: v.model_copy(deep=True) for k, v in self.nodes.items()},
            links={k: v.model_copy(deep=True) for k, v in self.links.items()},
            placement=self.placement.model_copy(deep=True),
            state_version=self.state_version,
            timestamp_s=timestamp_s,
        )
