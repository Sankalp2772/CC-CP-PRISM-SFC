"""Thread-safe simulation and orchestration state controller for the FastAPI backend."""

from __future__ import annotations

from collections import deque
import threading
import time
from typing import Deque, Dict, List, Optional
import numpy as np

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.feasibility.validator import validate_global_feasibility
from src.infrastructure.cluster_manager import ClusterManager
from src.orchestration.events import OrchestrationEvent
from src.orchestration.orchestrator import IntegratedOrchestrator
from src.api.schemas import (
    ApplicationPlacementResponse,
    ForecastResponse,
    InfrastructureResponse,
    LinkForecastInfo,
    LinkStatus,
    MicroservicePlacementInfo,
    NodeStatus,
    SystemStatusResponse,
    WorkflowSLOStatus,
)


class SimulationController:
    """Authoritative backend controller wrapping ClusterManager + IntegratedOrchestrator."""

    def __init__(self, config_path: str = "configs/default_scenario.yaml") -> None:
        self._lock = threading.RLock()
        self.config_path = config_path
        self.wall_start_s = time.monotonic()
        self._init_state()

    def _init_state(self) -> None:
        self.dag = build_ecommerce_dag()
        self.cluster = ClusterManager.from_yaml(self.config_path)
        self.orchestrator = IntegratedOrchestrator(
            cluster=self.cluster,
            dag=self.dag,
            scheduler_name="B4",
        )
        self.sim_state: str = "STOPPED"
        self.simulation_time_s: float = 0.0
        self.arrival_rate_rps: float = 25.0
        self.perf_history: Deque[Dict] = deque(maxlen=200)
        self.wf_latency_samples: Dict[str, Deque[float]] = {
            wf_id: deque(maxlen=200) for wf_id in self.dag.workflows
        }

    def reset(self) -> SystemStatusResponse:
        with self._lock:
            self._init_state()
            return self.get_status()

    def start(self) -> SystemStatusResponse:
        with self._lock:
            self.sim_state = "RUNNING"
            return self.get_status()

    def pause(self) -> SystemStatusResponse:
        with self._lock:
            if self.sim_state == "RUNNING":
                self.sim_state = "PAUSED"
            return self.get_status()

    def resume(self) -> SystemStatusResponse:
        with self._lock:
            if self.sim_state == "PAUSED":
                self.sim_state = "RUNNING"
            return self.get_status()

    def step(self, dt_s: float = 5.0) -> Dict:
        with self._lock:
            if self.sim_state == "STOPPED":
                self.sim_state = "RUNNING"
            self.simulation_time_s += dt_s
            self._record_perf_point()
            return self.get_snapshot()

    def select_scheduler(self, scheduler_name: str) -> SystemStatusResponse:
        with self._lock:
            self.orchestrator.scheduler_name = scheduler_name
            return self.get_status()

    def trigger_initial_placement(self) -> OrchestrationEvent:
        with self._lock:
            ev = self.orchestrator.initial_placement(
                arrival_rate_rps=self.arrival_rate_rps,
                current_time_s=self.simulation_time_s,
            )
            self._record_perf_point()
            return ev

    def trigger_reschedule(
        self,
        trigger: str = "MANUAL_RESCHEDULE",
        arrival_rate_rps: Optional[float] = None,
        force: bool = False,
    ) -> OrchestrationEvent:
        with self._lock:
            if arrival_rate_rps is not None:
                self.arrival_rate_rps = arrival_rate_rps
            ev = self.orchestrator.reschedule(
                trigger=trigger,
                arrival_rate_rps=self.arrival_rate_rps,
                current_time_s=self.simulation_time_s,
                force=force,
            )
            self._record_perf_point()
            return ev

    def inject_node_fault(self, node_id: str, available: bool) -> InfrastructureResponse:
        with self._lock:
            snap = self.cluster.snapshot()
            if node_id not in snap.nodes:
                raise KeyError(f"Unknown node_id: {node_id}")
            self.cluster.set_node_availability(node_id, available)
            return self.get_infrastructure()

    def _record_perf_point(self) -> None:
        snap = self.cluster.snapshot()
        assign = snap.placement.assignments
        wf_lats: Dict[str, float] = {}
        slo_violated = False
        if assign:
            val = validate_global_feasibility(
                assignments=assign,
                dag=self.dag,
                snapshot=snap,
                arrival_rate_rps=self.arrival_rate_rps,
            )
            wf_lats = val.workflow_latencies_ms
            for wf_id, lat in wf_lats.items():
                self.wf_latency_samples[wf_id].append(lat)
                if lat > self.dag.workflows[wf_id].slo.slo_ms:
                    slo_violated = True

        cpu_utils = [
            (n.cpu_capacity_vcpu - n.cpu_available_vcpu) / max(1e-6, n.cpu_capacity_vcpu)
            for n in snap.nodes.values()
        ]
        mem_utils = [
            (n.memory_capacity_mb - n.memory_available_mb) / max(1e-6, n.memory_capacity_mb)
            for n in snap.nodes.values()
        ]
        link_utils = [
            l.offered_traffic_mbps / max(1e-6, l.bandwidth_capacity_mbps)
            for l in snap.links.values()
        ]
        self.perf_history.append(
            {
                "simulation_time_s": self.simulation_time_s,
                "placement_version": snap.placement.version.version,
                "workflow_latencies_ms": wf_lats,
                "slo_violated": slo_violated,
                "mean_cpu_utilization": float(np.mean(cpu_utils)),
                "mean_mem_utilization": float(np.mean(mem_utils)),
                "mean_link_utilization": float(np.mean(link_utils)),
            }
        )

    def get_status(self) -> SystemStatusResponse:
        with self._lock:
            snap = self.cluster.snapshot()
            last_ev = self.orchestrator.events[-1] if self.orchestrator.events else None
            last_outcome = "NONE"
            if last_ev:
                last_outcome = last_ev.migration.outcome if last_ev.migration else last_ev.repair_status
            return SystemStatusResponse(
                sim_state=self.sim_state,  # type: ignore[arg-type]
                simulation_time_s=self.simulation_time_s,
                wall_clock_time_s=time.monotonic() - self.wall_start_s,
                placement_version=snap.placement.version.version,
                selected_scheduler=self.orchestrator.scheduler_name,
                arrival_rate_rps=self.arrival_rate_rps,
                active_node_count=sum(1 for n in snap.nodes.values() if n.available),
                total_node_count=len(snap.nodes),
                active_microservice_count=len(snap.placement.assignments),
                last_outcome=last_outcome,
            )

    def get_infrastructure(self) -> InfrastructureResponse:
        with self._lock:
            snap = self.cluster.snapshot()
            hosted: Dict[str, List[str]] = {nid: [] for nid in snap.nodes}
            for ms_id, nid in sorted(snap.placement.assignments.items()):
                if nid in hosted:
                    hosted[nid].append(ms_id)
            nodes = [
                NodeStatus(
                    node_id=nid,
                    cpu_capacity_vcpu=n.cpu_capacity_vcpu,
                    cpu_used_vcpu=n.cpu_capacity_vcpu - n.cpu_available_vcpu,
                    memory_capacity_mb=n.memory_capacity_mb,
                    memory_used_mb=n.memory_capacity_mb - n.memory_available_mb,
                    speed_factor=n.speed_factor,
                    available=n.available,
                    hosted_microservices=hosted[nid],
                )
                for nid, n in sorted(snap.nodes.items())
            ]
            links = [
                LinkStatus(
                    link_id=lid,
                    source_node=l.source_node,
                    target_node=l.target_node,
                    capacity_mbps=l.bandwidth_capacity_mbps,
                    used_bandwidth_mbps=l.offered_traffic_mbps,
                    available_bandwidth_mbps=max(0.0, l.bandwidth_capacity_mbps - l.offered_traffic_mbps),
                    utilization=l.offered_traffic_mbps / max(1e-6, l.bandwidth_capacity_mbps),
                    queueing_delay_ms=l.queueing_delay_ms,
                    base_latency_ms=l.base_latency_ms,
                    available=l.available,
                )
                for lid, l in sorted(snap.links.items())
            ]
            return InfrastructureResponse(
                simulation_time_s=self.simulation_time_s,
                placement_version=snap.placement.version.version,
                nodes=nodes,
                links=links,
            )

    def get_application(self) -> ApplicationPlacementResponse:
        with self._lock:
            snap = self.cluster.snapshot()
            assign = snap.placement.assignments
            deps: Dict[str, List[str]] = {ms_id: [] for ms_id in self.dag.microservices}
            for e in self.dag.edges.values():
                deps[e.source_ms].append(e.target_ms)

            ms_list = [
                MicroservicePlacementInfo(
                    ms_id=ms_id,
                    name=ms.name,
                    assigned_node=assign.get(ms_id),
                    cpu_demand_vcpu=ms.demand.cpu_vcpu,
                    memory_demand_mb=ms.demand.memory_mb,
                    stateless=ms.stateless,
                    dependencies=sorted(deps[ms_id]),
                    is_async_detached=(ms_id == "notification"),
                )
                for ms_id, ms in sorted(self.dag.microservices.items())
            ]
            edges = [
                {"source": e.source_ms, "target": e.target_ms, "comm_mode": e.comm_mode}
                for e in self.dag.edges.values()
            ]
            wf_list: List[WorkflowSLOStatus] = []
            for wf_id, wf in sorted(self.dag.workflows.items()):
                samples = list(self.wf_latency_samples[wf_id])
                cur = samples[-1] if samples else None
                p50 = float(np.percentile(samples, 50)) if samples else None
                p95 = float(np.percentile(samples, 95)) if len(samples) >= 5 else None
                wf_list.append(
                    WorkflowSLOStatus(
                        workflow_id=wf_id,
                        name=wf.name,
                        slo_threshold_ms=wf.slo.slo_ms,
                        current_latency_ms=cur,
                        p50_latency_ms=p50,
                        p95_latency_ms=p95,
                        sample_count=len(samples),
                        compliant=(cur <= wf.slo.slo_ms) if cur is not None else None,
                    )
                )
            return ApplicationPlacementResponse(
                placement_version=snap.placement.version.version,
                microservices=ms_list,
                edges=edges,
                workflows=wf_list,
            )

    def get_forecasts(self) -> ForecastResponse:
        with self._lock:
            snap = self.cluster.snapshot()
            links = [
                LinkForecastInfo(
                    link_id=lid,
                    observed_latency_ms=l.base_latency_ms + l.queueing_delay_ms,
                    forecast_latency_ms=None,
                    observed_available_bandwidth_mbps=max(0.0, l.bandwidth_capacity_mbps - l.offered_traffic_mbps),
                    forecast_available_bandwidth_mbps=None,
                    utilization=l.offered_traffic_mbps / max(1e-6, l.bandwidth_capacity_mbps),
                    queueing_delay_ms=l.queueing_delay_ms,
                    latency_model_selected="persistence_fallback",
                    bandwidth_model_selected="persistence_fallback",
                    forecast_horizon_s=5.0,
                    forecast_timestamp_s=self.simulation_time_s,
                    status="TELEMETRY_ONLY",
                )
                for lid, l in sorted(snap.links.items())
            ]
            return ForecastResponse(simulation_time_s=self.simulation_time_s, links=links)

    def get_snapshot(self) -> Dict:
        with self._lock:
            return {
                "status": self.get_status().model_dump(),
                "infrastructure": self.get_infrastructure().model_dump(),
                "application": self.get_application().model_dump(),
                "forecasts": self.get_forecasts().model_dump(),
                "events": [e.model_dump() for e in self.orchestrator.events[-20:]],
                "performance": list(self.perf_history),
            }
