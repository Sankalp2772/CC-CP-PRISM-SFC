"""SimPy discrete-event simulation engine for E-commerce DAG + microservice chains."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, List
import simpy

from src.application_model.models import ApplicationDAG, Workflow
from src.infrastructure.cluster_manager import ClusterManager
from simulation.network.network_simulator import NetworkSimulator


@dataclass
class SimulationResult:
    """Summary of completed requests and latencies from a simulation run."""

    completed_requests: int = 0
    slo_violations: int = 0
    latencies_ms: List[float] = field(default_factory=list)
    async_notifications_completed: int = 0


class PrismSimulationEngine:
    """Deterministic SimPy discrete-event simulator for PRISM-SFC."""

    def __init__(
        self,
        dag: ApplicationDAG,
        cluster: ClusterManager,
        workload_seed: int = 42,
        network_seed: int = 101,
    ) -> None:
        self.dag = dag
        self.cluster = cluster
        self.workload_rng = random.Random(workload_seed)
        self.network_rng = random.Random(network_seed)
        self.env = simpy.Environment()
        self.network = NetworkSimulator(self.env, self.cluster)
        self.service_queues: Dict[str, simpy.Resource] = {
            ms_id: simpy.Resource(self.env, capacity=1) for ms_id in dag.microservices
        }
        self.result = SimulationResult()

    def _invoke_service(self, ms_id: str):
        """SimPy process for single microservice queueing + processing."""
        node_id = self.cluster.placement.assignments[ms_id]
        speed = self.cluster.nodes[node_id].speed_factor
        proc_s = (self.dag.microservices[ms_id].base_processing_ms / speed) / 1000.0
        with self.service_queues[ms_id].request() as req:
            yield req
            yield self.env.timeout(proc_s)

    def _run_async_notification(self, src_ms: str, payload_mb: float):
        """Detached asynchronous Notification process off the synchronous critical path."""
        u = self.cluster.placement.assignments[src_ms]
        v = self.cluster.placement.assignments["notification"]
        if u != v:
            yield self.env.process(self.network.transmit(u, v, payload_mb))
        yield self.env.process(self._invoke_service("notification"))
        self.result.async_notifications_completed += 1

    def _execute_workflow(self, wf: Workflow):
        """Execute one request through sequential, parallel, conditional, and async stages."""
        t_start = self.env.now
        prev_stage: List[str] = []

        for stage in wf.ordered_stages:
            # Conditional check: if stage has incoming edges with prob < 1.0, sample
            active_ms: List[str] = []
            for ms_id in stage:
                if not prev_stage:
                    active_ms.append(ms_id)
                    continue
                # Find matching edge from prev_stage
                should_run = True
                for p_ms in prev_stage:
                    for eid, edge in self.dag.edges.items():
                        if edge.source_ms == p_ms and edge.target_ms == ms_id:
                            prob = wf.edge_probabilities.get(eid, 1.0)
                            if self.workload_rng.random() > prob:
                                should_run = False
                if should_run:
                    active_ms.append(ms_id)

            if not active_ms:
                break

            # Spawn parallel branch processes and synchronize via AllOf (max completion)
            procs = []
            for ms_id in active_ms:
                if prev_stage:
                    u = self.cluster.placement.assignments[prev_stage[0]]
                    v = self.cluster.placement.assignments[ms_id]
                    if u != v:
                        procs.append(self.env.process(self.network.transmit(u, v, 0.5)))
                procs.append(self.env.process(self._invoke_service(ms_id)))
            yield simpy.AllOf(self.env, procs)
            prev_stage = active_ms

        # Detached async Notification does NOT block synchronous latency
        for eid in wf.async_edges:
            edge = self.dag.edges[eid]
            if edge.source_ms in prev_stage or any(edge.source_ms in s for s in wf.ordered_stages):
                self.env.process(self._run_async_notification(edge.source_ms, edge.payload_mb))

        e2e_ms = (self.env.now - t_start) * 1000.0
        self.result.completed_requests += 1
        self.result.latencies_ms.append(e2e_ms)
        if e2e_ms > wf.slo.slo_ms:
            self.result.slo_violations += 1

    def _arrival_process(self, arrival_rate_rps: float, duration_s: float):
        """Poisson request arrival process."""
        wf_list = list(self.dag.workflows.values())
        weights = [w.selection_probability for w in wf_list]
        while self.env.now < duration_s:
            inter_arrival = self.workload_rng.expovariate(arrival_rate_rps)
            yield self.env.timeout(inter_arrival)
            if self.env.now >= duration_s:
                break
            wf = self.workload_rng.choices(wf_list, weights=weights, k=1)[0]
            self.env.process(self._execute_workflow(wf))

    def run(self, arrival_rate_rps: float, duration_s: float) -> SimulationResult:
        """Run deterministic simulation for duration_s seconds."""
        self.network.update_offered_traffic(self.dag, arrival_rate_rps)
        self.env.process(self._arrival_process(arrival_rate_rps, duration_s))
        self.env.run(until=duration_s)
        return self.result
