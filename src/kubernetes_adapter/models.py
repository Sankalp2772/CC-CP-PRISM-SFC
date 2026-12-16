"""Typed data models for Kubernetes node/workload discovery, telemetry, and execution."""

from __future__ import annotations

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class DiscoveredNode(BaseModel):
    node_name: str
    uid: str
    ready: bool
    schedulable: bool
    is_control_plane: bool
    cpu_capacity_vcpu: float
    cpu_allocatable_vcpu: float
    memory_capacity_mb: float
    memory_allocatable_mb: float
    labels: Dict[str, str] = Field(default_factory=dict)


class DiscoveredWorkload(BaseModel):
    ms_id: str
    deployment_name: str
    namespace: str
    resource_version: str
    replicas: int
    ready_replicas: int
    assigned_nodes: List[str] = Field(default_factory=list)
    pod_names: List[str] = Field(default_factory=list)
    pod_uids: List[str] = Field(default_factory=list)
    restart_count: int = 0
    available: bool = False


class NetworkTelemetryAvailability(BaseModel):
    available: bool = False
    source: str = "unavailable"
    stale: bool = True
    reason: str = "No Prometheus or real-cluster network telemetry configured."


class DryRunPatch(BaseModel):
    ms_id: str
    deployment_name: str
    namespace: str
    resource_version: str
    target_node: str
    patch_body: Dict


class ExecutionRecord(BaseModel):
    request_id: str
    ms_id: str
    previous_node: Optional[str]
    target_node: str
    dry_run: bool
    applied: bool
    ready_verified: bool
    rolled_back: bool
    rollback_verified: bool = False
    manual_intervention_required: bool = False
    error: str = ""
