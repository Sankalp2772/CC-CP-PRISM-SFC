"""Five approved heuristic schedulers (B1-B5) for PRISM-SFC."""

from __future__ import annotations

import time
from typing import Dict, List, Tuple
import networkx as nx

from src.application_model.ecommerce_dag import to_networkx_dag
from src.application_model.models import ApplicationDAG
from src.schedulers.interface import BaseScheduler, CandidatePlacement, SchedulerContext


def _hybrid_ms_order(dag: ApplicationDAG) -> List[str]:
    """Order microservices by DAG topological order, breaking ties by degree and ms_id."""
    g = to_networkx_dag(dag)
    return list(nx.lexicographical_topological_sort(g, key=lambda m: (-g.degree(m), m)))


def _eligible_nodes(
    ms_id: str,
    context: SchedulerContext,
    rem_cpu: Dict[str, float],
    rem_mem: Dict[str, int],
) -> List[str]:
    """Return sorted list of eligible nodes with sufficient remaining CPU and memory."""
    ms = context.dag.microservices[ms_id]
    eligible = []
    for nid in sorted(context.snapshot.nodes.keys()):
        node = context.snapshot.nodes[nid]
        if not node.available:
            continue
        if ms.eligible_nodes is not None and nid not in ms.eligible_nodes:
            continue
        if rem_cpu[nid] + 1e-9 >= ms.demand.cpu_vcpu and rem_mem[nid] >= ms.demand.memory_mb:
            eligible.append(nid)
    return eligible


def _link_latency_ms(
    u: str,
    v: str,
    context: SchedulerContext,
    use_forecast: bool,
) -> float:
    """Estimate inter-node latency between u and v (0.0 if co-located)."""
    if u == v:
        return 0.0
    # Find direct link or sum base latencies along shortest path
    total = 0.0
    for lid, link in context.snapshot.links.items():
        if {link.source_node, link.target_node} == {u, v}:
            if use_forecast and lid in context.forecasts and context.forecasts[lid].status == "VALID":
                return context.forecasts[lid].predicted_latency_ms
            if lid in context.telemetry and not context.telemetry[lid].stale:
                return context.telemetry[lid].observed_latency_ms
            return link.base_latency_ms
    # Fallback multi-hop approximation via shortest path
    g = nx.Graph()
    for lid, link in context.snapshot.links.items():
        if link.available:
            lat = link.base_latency_ms
            if use_forecast and lid in context.forecasts and context.forecasts[lid].status == "VALID":
                lat = context.forecasts[lid].predicted_latency_ms
            elif lid in context.telemetry and not context.telemetry[lid].stale:
                lat = context.telemetry[lid].observed_latency_ms
            g.add_edge(link.source_node, link.target_node, weight=lat)
    if nx.has_path(g, u, v):
        total = float(nx.shortest_path_length(g, u, v, weight="weight"))
    else:
        total = 1e6
    return total


def estimate_chain_latency_ms(
    assignments: Dict[str, str],
    context: SchedulerContext,
    use_forecast: bool = False,
) -> float:
    """Compute weighted complete-chain latency across all workflows (parallel max, async detached)."""
    total_weighted = 0.0
    for wf in context.dag.workflows.values():
        wf_lat = 0.0
        prev_stage: List[str] = []
        for stage in wf.ordered_stages:
            stage_delays = []
            for ms_id in stage:
                nid = assignments.get(ms_id)
                if nid is None:
                    continue
                speed = context.snapshot.nodes[nid].speed_factor
                proc = context.dag.microservices[ms_id].base_processing_ms / speed
                comm = 0.0
                if prev_stage:
                    comm = max(
                        (_link_latency_ms(assignments[p], nid, context, use_forecast) for p in prev_stage if p in assignments),
                        default=0.0,
                    )
                stage_delays.append(proc + comm)
            if stage_delays:
                wf_lat += max(stage_delays)
            prev_stage = stage
        total_weighted += wf.selection_probability * wf_lat
    return total_weighted


class FirstFitScheduler(BaseScheduler):
    """B1: Resource-Aware First Fit."""

    scheduler_id = "B1_FirstFit"

    def schedule(self, context: SchedulerContext) -> CandidatePlacement:
        t0 = time.perf_counter()
        rem_cpu = {nid: n.cpu_capacity_vcpu for nid, n in context.snapshot.nodes.items()}
        rem_mem = {nid: n.memory_capacity_mb for nid, n in context.snapshot.nodes.items()}
        assignments: Dict[str, str] = {}
        complete = True

        for ms_id in _hybrid_ms_order(context.dag):
            elig = _eligible_nodes(ms_id, context, rem_cpu, rem_mem)
            if not elig:
                complete = False
                break
            chosen = elig[0]
            assignments[ms_id] = chosen
            rem_cpu[chosen] -= context.dag.microservices[ms_id].demand.cpu_vcpu
            rem_mem[chosen] -= context.dag.microservices[ms_id].demand.memory_mb

        return CandidatePlacement(
            scheduler_id=self.scheduler_id,
            assignments=assignments,
            decision_time_ms=(time.perf_counter() - t0) * 1000.0,
            complete=complete,
        )


class BestFitScheduler(BaseScheduler):
    """B2: Resource-Aware Best Fit minimizing normalized remaining resource waste."""

    scheduler_id = "B2_BestFit"

    def schedule(self, context: SchedulerContext) -> CandidatePlacement:
        t0 = time.perf_counter()
        rem_cpu = {nid: n.cpu_capacity_vcpu for nid, n in context.snapshot.nodes.items()}
        rem_mem = {nid: n.memory_capacity_mb for nid, n in context.snapshot.nodes.items()}
        assignments: Dict[str, str] = {}
        complete = True

        for ms_id in _hybrid_ms_order(context.dag):
            elig = _eligible_nodes(ms_id, context, rem_cpu, rem_mem)
            if not elig:
                complete = False
                break
            d = context.dag.microservices[ms_id].demand

            def _waste(nid: str) -> Tuple[float, str]:
                node = context.snapshot.nodes[nid]
                r_cpu = (rem_cpu[nid] - d.cpu_vcpu) / node.cpu_capacity_vcpu
                r_mem = (rem_mem[nid] - d.memory_mb) / node.memory_capacity_mb
                return (r_cpu + r_mem, nid)

            chosen = min(elig, key=_waste)
            assignments[ms_id] = chosen
            rem_cpu[chosen] -= d.cpu_vcpu
            rem_mem[chosen] -= d.memory_mb

        return CandidatePlacement(
            scheduler_id=self.scheduler_id,
            assignments=assignments,
            decision_time_ms=(time.perf_counter() - t0) * 1000.0,
            complete=complete,
        )


class NetworkAwareGreedyScheduler(BaseScheduler):
    """B3: Network-Aware Greedy minimizing communication latency to placed neighbors."""

    scheduler_id = "B3_NetworkAwareGreedy"

    def schedule(self, context: SchedulerContext) -> CandidatePlacement:
        t0 = time.perf_counter()
        rem_cpu = {nid: n.cpu_capacity_vcpu for nid, n in context.snapshot.nodes.items()}
        rem_mem = {nid: n.memory_capacity_mb for nid, n in context.snapshot.nodes.items()}
        assignments: Dict[str, str] = {}
        complete = True

        for ms_id in _hybrid_ms_order(context.dag):
            elig = _eligible_nodes(ms_id, context, rem_cpu, rem_mem)
            if not elig:
                complete = False
                break

            def _comm_cost(nid: str) -> Tuple[float, str]:
                cost = 0.0
                for edge in context.dag.edges.values():
                    if edge.comm_mode == "async":
                        continue
                    if edge.target_ms == ms_id and edge.source_ms in assignments:
                        cost += _link_latency_ms(assignments[edge.source_ms], nid, context, use_forecast=False)
                    elif edge.source_ms == ms_id and edge.target_ms in assignments:
                        cost += _link_latency_ms(nid, assignments[edge.target_ms], context, use_forecast=False)
                return (cost, nid)

            chosen = min(elig, key=_comm_cost)
            assignments[ms_id] = chosen
            rem_cpu[chosen] -= context.dag.microservices[ms_id].demand.cpu_vcpu
            rem_mem[chosen] -= context.dag.microservices[ms_id].demand.memory_mb

        return CandidatePlacement(
            scheduler_id=self.scheduler_id,
            assignments=assignments,
            decision_time_ms=(time.perf_counter() - t0) * 1000.0,
            complete=complete,
        )


class ChainAwareGreedyScheduler(BaseScheduler):
    """B4: Chain-Aware Greedy evaluating complete-chain latency using current telemetry."""

    scheduler_id = "B4_ChainAwareGreedy"
    use_forecast = False

    def schedule(self, context: SchedulerContext) -> CandidatePlacement:
        t0 = time.perf_counter()
        rem_cpu = {nid: n.cpu_capacity_vcpu for nid, n in context.snapshot.nodes.items()}
        rem_mem = {nid: n.memory_capacity_mb for nid, n in context.snapshot.nodes.items()}
        assignments: Dict[str, str] = {}
        complete = True

        for ms_id in _hybrid_ms_order(context.dag):
            elig = _eligible_nodes(ms_id, context, rem_cpu, rem_mem)
            if not elig:
                complete = False
                break

            def _chain_score(nid: str) -> Tuple[float, str]:
                trial = dict(assignments)
                trial[ms_id] = nid
                return (estimate_chain_latency_ms(trial, context, use_forecast=self.use_forecast), nid)

            chosen = min(elig, key=_chain_score)
            assignments[ms_id] = chosen
            rem_cpu[chosen] -= context.dag.microservices[ms_id].demand.cpu_vcpu
            rem_mem[chosen] -= context.dag.microservices[ms_id].demand.memory_mb

        return CandidatePlacement(
            scheduler_id=self.scheduler_id,
            assignments=assignments,
            decision_time_ms=(time.perf_counter() - t0) * 1000.0,
            complete=complete,
        )


class PredictiveNetworkAwareScheduler(ChainAwareGreedyScheduler):
    """B5: Predictive Network-Aware Heuristic using selected forecast results."""

    scheduler_id = "B5_PredictiveNetworkAware"
    use_forecast = True
