"""Deterministic global feasibility validator for PRISM-SFC."""

from __future__ import annotations

import time
from typing import Dict, List

from src.application_model.models import ApplicationDAG
from src.feasibility.result_models import ConstraintViolation, FeasibilityResult
from src.infrastructure.models import InfrastructureSnapshot, NetworkTelemetry


def _shortest_path_links(
    src_node: str,
    dst_node: str,
    snapshot: InfrastructureSnapshot,
) -> List[str]:
    """Deterministic BFS shortest-hop path of link IDs between two nodes."""
    if src_node == dst_node:
        return []
    adj: Dict[str, List[tuple[str, str]]] = {nid: [] for nid in snapshot.nodes}
    for lid, link in sorted(snapshot.links.items()):
        if not link.available:
            continue
        adj.setdefault(link.source_node, []).append((link.target_node, lid))
        adj.setdefault(link.target_node, []).append((link.source_node, lid))

    visited = {src_node}
    queue: List[tuple[str, List[str]]] = [(src_node, [])]
    while queue:
        curr, path = queue.pop(0)
        for nxt, lid in sorted(adj.get(curr, [])):
            if nxt == dst_node:
                return path + [lid]
            if nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, path + [lid]))
    return []


def _edge_rate_rps(dag: ApplicationDAG, edge_id: str, arrival_rate_rps: float) -> float:
    return sum(
        arrival_rate_rps * wf.selection_probability * wf.edge_probabilities.get(edge_id, 1.0)
        for wf in dag.workflows.values()
        if edge_id in wf.edge_probabilities
    )


def _link_latency_ms(
    link_id: str,
    snapshot: InfrastructureSnapshot,
    telemetry: Dict[str, NetworkTelemetry],
) -> float:
    if link_id in telemetry:
        return telemetry[link_id].observed_latency_ms
    return snapshot.links[link_id].base_latency_ms


def validate_global_feasibility(
    assignments: Dict[str, str],
    dag: ApplicationDAG,
    snapshot: InfrastructureSnapshot,
    telemetry: Dict[str, NetworkTelemetry] | None = None,
    arrival_rate_rps: float = 25.0,
    slo_safety_margin_ms: float = 5.0,
) -> FeasibilityResult:
    """Validate assignment completeness, node resources, shared-link bandwidth, and complete-chain SLOs."""
    t0 = time.perf_counter()
    telem = telemetry or {}
    violations: List[ConstraintViolation] = []

    # 1. Assignment completeness & node availability/eligibility
    if set(assignments.keys()) != set(dag.microservices.keys()):
        missing = sorted(set(dag.microservices.keys()) - set(assignments.keys()))
        extra = sorted(set(assignments.keys()) - set(dag.microservices.keys()))
        violations.append(
            ConstraintViolation(
                category="COMPLETENESS",
                entity_id="assignment_set",
                message=f"Incomplete or mismatched assignments: missing={missing}, extra={extra}",
            )
        )
        return FeasibilityResult(
            feasible=False,
            violations=violations,
            validation_duration_ms=(time.perf_counter() - t0) * 1000.0,
        )

    cpu_used: Dict[str, float] = {nid: 0.0 for nid in snapshot.nodes}
    mem_used: Dict[str, float] = {nid: 0.0 for nid in snapshot.nodes}

    for ms_id, nid in sorted(assignments.items()):
        if nid not in snapshot.nodes:
            violations.append(
                ConstraintViolation(
                    category="NODE_AVAILABILITY",
                    entity_id=nid,
                    message=f"Unknown node {nid} for {ms_id}",
                )
            )
            continue
        node = snapshot.nodes[nid]
        if not node.available:
            violations.append(
                ConstraintViolation(
                    category="NODE_AVAILABILITY",
                    entity_id=nid,
                    message=f"Node {nid} is unavailable for {ms_id}",
                )
            )
        ms = dag.microservices[ms_id]
        if ms.eligible_nodes is not None and nid not in ms.eligible_nodes:
            violations.append(
                ConstraintViolation(
                    category="NODE_ELIGIBILITY",
                    entity_id=ms_id,
                    message=f"Node {nid} is not eligible for {ms_id}",
                )
            )
        # Shared microservice demand counted exactly once per placed microservice
        cpu_used[nid] += ms.demand.cpu_vcpu
        mem_used[nid] += ms.demand.memory_mb

    for nid, node in sorted(snapshot.nodes.items()):
        if cpu_used[nid] > node.cpu_capacity_vcpu + 1e-9:
            violations.append(
                ConstraintViolation(
                    category="NODE_CPU",
                    entity_id=nid,
                    message=f"CPU demand {cpu_used[nid]:.2f} exceeds capacity {node.cpu_capacity_vcpu:.2f}",
                    observed_value=cpu_used[nid],
                    limit_value=node.cpu_capacity_vcpu,
                )
            )
        if mem_used[nid] > node.memory_capacity_mb + 1e-9:
            violations.append(
                ConstraintViolation(
                    category="NODE_MEMORY",
                    entity_id=nid,
                    message=f"Memory demand {mem_used[nid]:.2f} exceeds capacity {node.memory_capacity_mb:.2f}",
                    observed_value=mem_used[nid],
                    limit_value=node.memory_capacity_mb,
                )
            )

    # 2. Shared-link traffic aggregation: B_existing_l + B_candidate_l <= B_capacity_l
    link_candidate_mbps: Dict[str, float] = {lid: 0.0 for lid in snapshot.links}
    for edge in dag.edges.values():
        src_n = assignments.get(edge.source_ms)
        dst_n = assignments.get(edge.target_ms)
        if src_n is None or dst_n is None or src_n not in snapshot.nodes or dst_n not in snapshot.nodes:
            continue
        if src_n == dst_n:
            continue
        path_links = _shortest_path_links(src_n, dst_n, snapshot)
        if not path_links:
            violations.append(
                ConstraintViolation(
                    category="LINK_AVAILABILITY",
                    entity_id=f"{src_n}->{dst_n}",
                    message=f"No available path between {src_n} and {dst_n} for {edge.source_ms}->{edge.target_ms}",
                )
            )
            continue
        edge_rate = _edge_rate_rps(dag, edge.edge_id, arrival_rate_rps)
        # Convert request rate * payload_mb to Mbps (payload_mb * 8 * rate)
        edge_mbps = edge_rate * (edge.payload_mb * 8.0)
        for lid in path_links:
            link_candidate_mbps[lid] += edge_mbps

    for lid, link in sorted(snapshot.links.items()):
        if not link.available and link_candidate_mbps[lid] > 0.0:
            violations.append(
                ConstraintViolation(
                    category="LINK_AVAILABILITY",
                    entity_id=lid,
                    message=f"Link {lid} is unavailable",
                )
            )
        total_bw = link.offered_traffic_mbps + link_candidate_mbps[lid]
        if total_bw > link.bandwidth_capacity_mbps + 1e-9:
            violations.append(
                ConstraintViolation(
                    category="LINK_BANDWIDTH",
                    entity_id=lid,
                    message=(
                        f"B_existing ({link.offered_traffic_mbps:.2f}) + B_candidate ({link_candidate_mbps[lid]:.2f}) "
                        f"= {total_bw:.2f} Mbps > capacity {link.bandwidth_capacity_mbps:.2f} Mbps"
                    ),
                    observed_value=total_bw,
                    limit_value=link.bandwidth_capacity_mbps,
                )
            )

    # 3. Complete-chain SLO validation (sequential + parallel max + conservative safety margin)
    # Detached asynchronous notification is excluded from synchronous ordered_stages.
    workflow_latencies: Dict[str, float] = {}
    for wf_id, wf in sorted(dag.workflows.items()):
        wf_lat = 0.0
        prev_stage: List[str] = []
        for stage in wf.ordered_stages:
            stage_delays: List[float] = []
            for ms_id in stage:
                nid = assignments.get(ms_id)
                if nid is None or nid not in snapshot.nodes:
                    continue
                speed = snapshot.nodes[nid].speed_factor
                proc = dag.microservices[ms_id].base_processing_ms / speed
                comm = 0.0
                if prev_stage:
                    comm = max(
                        (
                            sum(
                                _link_latency_ms(lid, snapshot, telem)
                                for lid in _shortest_path_links(assignments[p], nid, snapshot)
                            )
                            for p in prev_stage
                            if p in assignments and assignments[p] in snapshot.nodes
                        ),
                        default=0.0,
                    )
                stage_delays.append(proc + comm)
            if stage_delays:
                wf_lat += max(stage_delays)
            prev_stage = stage
        workflow_latencies[wf_id] = wf_lat
        if wf_lat + slo_safety_margin_ms > wf.slo.slo_ms + 1e-9:
            violations.append(
                ConstraintViolation(
                    category="WORKFLOW_SLO",
                    entity_id=wf_id,
                    message=(
                        f"Workflow {wf_id} latency {wf_lat:.2f} + margin {slo_safety_margin_ms:.2f} "
                        f"> SLO {wf.slo.slo_ms:.2f} ms"
                    ),
                    observed_value=wf_lat + slo_safety_margin_ms,
                    limit_value=wf.slo.slo_ms,
                )
            )

    return FeasibilityResult(
        feasible=len(violations) == 0,
        violations=violations,
        workflow_latencies_ms=workflow_latencies,
        link_candidate_traffic_mbps=link_candidate_mbps,
        validation_duration_ms=(time.perf_counter() - t0) * 1000.0,
    )
