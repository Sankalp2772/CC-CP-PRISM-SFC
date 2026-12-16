"""Core domain models for Kubernetes edge infrastructure, network links, and placements."""

from __future__ import annotations

from typing import Dict
from pydantic import BaseModel, ConfigDict, Field, model_validator


class EdgeNode(BaseModel):
    """Heterogeneous Kubernetes edge worker node."""

    node_id: str = Field(..., min_length=1)
    cpu_capacity_vcpu: float = Field(..., gt=0.0)
    memory_capacity_mb: int = Field(..., gt=0)
    cpu_available_vcpu: float = Field(..., ge=0.0)
    memory_available_mb: int = Field(..., ge=0)
    speed_factor: float = Field(default=1.0, gt=0.0, description="Relative processing factor mu_n.")
    available: bool = Field(default=True)

    @model_validator(mode="after")
    def _check_bounds(self) -> "EdgeNode":
        if self.cpu_available_vcpu > self.cpu_capacity_vcpu + 1e-9:
            raise ValueError(f"Node {self.node_id}: cpu_available exceeds cpu_capacity.")
        if self.memory_available_mb > self.memory_capacity_mb:
            raise ValueError(f"Node {self.node_id}: memory_available exceeds memory_capacity.")
        return self


class NetworkLink(BaseModel):
    """Inter-node communication link in H=(N, L)."""

    link_id: str = Field(..., min_length=1)
    source_node: str = Field(..., min_length=1)
    target_node: str = Field(..., min_length=1)
    base_latency_ms: float = Field(..., ge=0.0, description="Propagation/baseline latency in ms.")
    bandwidth_capacity_mbps: float = Field(..., gt=0.0, description="Total link capacity in Mbps.")
    offered_traffic_mbps: float = Field(default=0.0, ge=0.0, description="Current offered traffic in Mbps.")
    queueing_delay_ms: float = Field(default=0.0, ge=0.0, description="Observed SimPy queueing delay in ms.")
    available: bool = Field(default=True)

    @property
    def used_bandwidth_mbps(self) -> float:
        """Actual served/used bandwidth in Mbps."""
        return min(self.offered_traffic_mbps, self.bandwidth_capacity_mbps) if self.available else 0.0

    @property
    def available_bandwidth_mbps(self) -> float:
        """Residual usable bandwidth in Mbps."""
        if not self.available:
            return 0.0
        return max(0.0, self.bandwidth_capacity_mbps - self.offered_traffic_mbps)

    @property
    def utilization(self) -> float:
        """Dimensionless link utilization rho_l in [0, 1]."""
        if not self.available:
            return 1.0
        return 1.0 - (self.available_bandwidth_mbps / self.bandwidth_capacity_mbps)


class NetworkTelemetry(BaseModel):
    """Timestamped network telemetry record for a link."""

    timestamp_s: float = Field(..., ge=0.0)
    link_id: str = Field(..., min_length=1)
    observed_latency_ms: float = Field(..., ge=0.0)
    available_bandwidth_mbps: float = Field(..., ge=0.0)
    utilization: float = Field(..., ge=0.0, le=1.0)
    queueing_delay_ms: float = Field(..., ge=0.0)
    stale: bool = Field(default=False)


class PlacementVersion(BaseModel):
    """Version identifier for optimistic concurrency control."""

    model_config = ConfigDict(frozen=True)

    version: int = Field(default=0, ge=0)
    timestamp_s: float = Field(default=0.0, ge=0.0)


class Placement(BaseModel):
    """Mapping from microservice IDs to edge worker node IDs."""

    assignments: Dict[str, str] = Field(default_factory=dict)
    version: PlacementVersion = Field(default_factory=PlacementVersion)


class InfrastructureSnapshot(BaseModel):
    """Immutable point-in-time snapshot of cluster nodes, links, and placement."""

    model_config = ConfigDict(frozen=True)

    nodes: Dict[str, EdgeNode]
    links: Dict[str, NetworkLink]
    placement: Placement
    state_version: int = Field(default=0, ge=0)
    timestamp_s: float = Field(default=0.0, ge=0.0)
