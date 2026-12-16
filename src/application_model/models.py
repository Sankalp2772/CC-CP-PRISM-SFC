"""Core domain models for the E-commerce + Digital Payment application DAG and workflows."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field, model_validator


class ResourceDemand(BaseModel):
    """Compute resource demand for a microservice pod."""

    cpu_vcpu: float = Field(..., gt=0.0, description="CPU demand in vCPU.")
    memory_mb: int = Field(..., gt=0, description="Memory demand in MB.")


class Microservice(BaseModel):
    """Containerized application microservice deployed as a single Kubernetes pod."""

    ms_id: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    demand: ResourceDemand
    base_processing_ms: float = Field(..., gt=0.0, description="Base processing time in ms.")
    stateless: bool = Field(default=True, description="Stateless-migratable flag (ASM-01).")
    eligible_nodes: Optional[List[str]] = Field(
        default=None, description="Optional subset of eligible node IDs; None means all active nodes."
    )


class DependencyEdge(BaseModel):
    """Directed communication/dependency edge between two microservices."""

    edge_id: str = Field(..., min_length=1)
    source_ms: str = Field(..., min_length=1)
    target_ms: str = Field(..., min_length=1)
    payload_mb: float = Field(..., gt=0.0, description="Average payload per invocation in Mb.")
    comm_mode: Literal["sync", "async"] = Field(default="sync")

    @model_validator(mode="after")
    def _no_self_loop(self) -> "DependencyEdge":
        if self.source_ms == self.target_ms:
            raise ValueError(f"Self-loop not allowed on edge {self.edge_id}: {self.source_ms}")
        return self


class SLOSpecification(BaseModel):
    """End-to-end latency SLO for a workflow/microservice chain."""

    slo_ms: float = Field(..., gt=0.0, description="Maximum acceptable end-to-end latency in ms.")
    safety_margin_ms: float = Field(default=0.0, ge=0.0, description="Conservative margin delta_w in ms.")


class Workflow(BaseModel):
    """Ordered microservice chain / DAG subgraph for a request workflow."""

    workflow_id: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    selection_probability: float = Field(..., gt=0.0, le=1.0)
    ordered_stages: List[List[str]] = Field(
        ...,
        min_length=1,
        description="Sequential stages; each stage is a list of microservice IDs executed in parallel.",
    )
    edge_probabilities: Dict[str, float] = Field(
        default_factory=dict, description="Conditional invocation probability pi_{i,j}^w per edge_id."
    )
    async_edges: List[str] = Field(
        default_factory=list, description="Detached asynchronous edge IDs off the synchronous critical path."
    )
    slo: SLOSpecification


class ApplicationDAG(BaseModel):
    """Complete application DAG G=(V, E) and its derived workflows W."""

    app_id: str = Field(..., min_length=1)
    microservices: Dict[str, Microservice]
    edges: Dict[str, DependencyEdge]
    workflows: Dict[str, Workflow]

    @model_validator(mode="after")
    def _validate_structure(self) -> "ApplicationDAG":
        for edge in self.edges.values():
            if edge.source_ms not in self.microservices or edge.target_ms not in self.microservices:
                raise ValueError(f"Edge {edge.edge_id} references unknown microservice.")
        prob_sum = sum(w.selection_probability for w in self.workflows.values())
        if abs(prob_sum - 1.0) > 1e-6:
            raise ValueError(f"Workflow selection probabilities must sum to 1.0, got {prob_sum}.")
        for wf in self.workflows.values():
            for stage in wf.ordered_stages:
                for ms_id in stage:
                    if ms_id not in self.microservices:
                        raise ValueError(f"Workflow {wf.workflow_id} references unknown microservice {ms_id}.")
            for eid in wf.async_edges:
                if eid not in self.edges:
                    raise ValueError(f"Workflow {wf.workflow_id} references unknown async edge {eid}.")
        return self
