"""Typed Pydantic API contracts with explicit units for PRISM-SFC monitoring."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class SystemStatusResponse(BaseModel):
    sim_state: Literal["RUNNING", "PAUSED", "STOPPED"]
    simulation_time_s: float
    wall_clock_time_s: float
    placement_version: int
    selected_scheduler: str
    arrival_rate_rps: float
    active_node_count: int
    total_node_count: int
    active_microservice_count: int
    last_outcome: str = "NONE"


class NodeStatus(BaseModel):
    node_id: str
    cpu_capacity_vcpu: float
    cpu_used_vcpu: float
    memory_capacity_mb: float
    memory_used_mb: float
    speed_factor: float
    available: bool
    hosted_microservices: List[str] = Field(default_factory=list)


class LinkStatus(BaseModel):
    link_id: str
    source_node: str
    target_node: str
    capacity_mbps: float
    used_bandwidth_mbps: float
    available_bandwidth_mbps: float
    utilization: float
    queueing_delay_ms: float
    base_latency_ms: float
    available: bool


class InfrastructureResponse(BaseModel):
    simulation_time_s: float
    placement_version: int
    nodes: List[NodeStatus]
    links: List[LinkStatus]


class MicroservicePlacementInfo(BaseModel):
    ms_id: str
    name: str
    assigned_node: Optional[str]
    cpu_demand_vcpu: float
    memory_demand_mb: float
    stateless: bool
    dependencies: List[str] = Field(default_factory=list)
    is_async_detached: bool = False


class WorkflowSLOStatus(BaseModel):
    workflow_id: str
    name: str
    slo_threshold_ms: float
    current_latency_ms: Optional[float]
    p50_latency_ms: Optional[float]
    p95_latency_ms: Optional[float]
    sample_count: int
    compliant: Optional[bool]


class ApplicationPlacementResponse(BaseModel):
    placement_version: int
    microservices: List[MicroservicePlacementInfo]
    edges: List[Dict[str, str]]
    workflows: List[WorkflowSLOStatus]


class LinkForecastInfo(BaseModel):
    link_id: str
    observed_latency_ms: float
    forecast_latency_ms: Optional[float]
    observed_available_bandwidth_mbps: float
    forecast_available_bandwidth_mbps: Optional[float]
    utilization: float
    queueing_delay_ms: float
    latency_model_selected: str
    bandwidth_model_selected: str
    forecast_horizon_s: float
    forecast_timestamp_s: Optional[float]
    status: str


class ForecastResponse(BaseModel):
    simulation_time_s: float
    links: List[LinkForecastInfo]


class ControlStepRequest(BaseModel):
    dt_s: float = Field(default=5.0, gt=0.0, le=300.0)


class SchedulerSelectRequest(BaseModel):
    scheduler_name: Literal["B1", "B2", "B3", "B4", "B5", "MAPPO", "CentralizedPPO"]


class RescheduleRequest(BaseModel):
    trigger: str = "MANUAL_RESCHEDULE"
    arrival_rate_rps: Optional[float] = Field(default=None, gt=0.0, le=500.0)
    force: bool = False


class FaultInjectionRequest(BaseModel):
    entity_id: str
    available: bool
