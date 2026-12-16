"""Scaled integer CP-SAT constraint model builder for PRISM-SFC."""

from __future__ import annotations

from typing import Dict, List, Tuple

from ortools.sat.python import cp_model

from src.application_model.models import ApplicationDAG
from src.feasibility.validator import _edge_rate_rps, _link_latency_ms, _shortest_path_links
from src.infrastructure.models import InfrastructureSnapshot, NetworkTelemetry


def build_cpsat_model(
    dag: ApplicationDAG,
    snapshot: InfrastructureSnapshot,
    telemetry: Dict[str, NetworkTelemetry] | None = None,
    arrival_rate_rps: float = 25.0,
    slo_safety_margin_ms: float = 5.0,
    scale_factor: int = 1000,
) -> Tuple[cp_model.CpModel, Dict[Tuple[str, str], cp_model.IntVar], List[str], List[str]]:
    """Build scaled integer CP-SAT model with assignment, resource, bandwidth, and linearized SLO constraints."""
    model = cp_model.CpModel()
    telem = telemetry or {}
    ms_ids = sorted(dag.microservices.keys())
    node_ids = sorted(snapshot.nodes.keys())

    # Binary assignment variables x[i, n]
    x: Dict[Tuple[str, str], cp_model.IntVar] = {}
    for i in ms_ids:
        ms = dag.microservices[i]
        for n in node_ids:
            var = model.NewBoolVar(f"x_{i}_{n}")
            x[(i, n)] = var
            node = snapshot.nodes[n]
            if not node.available or (ms.eligible_nodes is not None and n not in ms.eligible_nodes):
                model.Add(var == 0)

    # Exactly one node per microservice
    for i in ms_ids:
        model.Add(sum(x[(i, n)] for n in node_ids) == 1)

    # Node CPU and memory capacity constraints (scaled integer)
    for n in node_ids:
        node = snapshot.nodes[n]
        cpu_cap = int(round(node.cpu_capacity_vcpu * scale_factor))
        mem_cap = int(round(node.memory_capacity_mb * scale_factor))
        model.Add(
            sum(int(round(dag.microservices[i].demand.cpu_vcpu * scale_factor)) * x[(i, n)] for i in ms_ids)
            <= cpu_cap
        )
        model.Add(
            sum(int(round(dag.microservices[i].demand.memory_mb * scale_factor)) * x[(i, n)] for i in ms_ids)
            <= mem_cap
        )

    # Precompute pairwise node-to-node shortest-path links and latencies
    pair_links: Dict[Tuple[str, str], List[str]] = {}
    pair_lat_scaled: Dict[Tuple[str, str], int] = {}
    for n1 in node_ids:
        for n2 in node_ids:
            links = _shortest_path_links(n1, n2, snapshot)
            pair_links[(n1, n2)] = links
            if n1 != n2 and not links:
                pair_lat_scaled[(n1, n2)] = 10**9  # unreachable
            else:
                lat = sum(_link_latency_ms(lid, snapshot, telem) for lid in links)
                pair_lat_scaled[(n1, n2)] = int(round(lat * scale_factor))

    # Linearized edge placement indicators y[edge_idx, n1, n2] = x[src, n1] * x[dst, n2]
    link_terms: Dict[str, List[cp_model.LinearExpr]] = {lid: [] for lid in snapshot.links}
    edge_lat_vars: Dict[Tuple[str, str], cp_model.IntVar] = {}

    for edge in dag.edges.values():
        edge_rate = _edge_rate_rps(dag, edge.edge_id, arrival_rate_rps)
        edge_mbps_scaled = int(round(edge_rate * (edge.payload_mb * 8.0) * scale_factor))
        lat_terms: List[cp_model.LinearExpr] = []
        for n1 in node_ids:
            for n2 in node_ids:
                y = model.NewBoolVar(f"y_{edge.source_ms}_{edge.target_ms}_{n1}_{n2}")
                model.Add(y <= x[(edge.source_ms, n1)])
                model.Add(y <= x[(edge.target_ms, n2)])
                model.Add(y >= x[(edge.source_ms, n1)] + x[(edge.target_ms, n2)] - 1)
                if n1 != n2 and not pair_links[(n1, n2)]:
                    model.Add(y == 0)
                for lid in pair_links[(n1, n2)]:
                    link_terms[lid].append(edge_mbps_scaled * y)
                lat_terms.append(pair_lat_scaled[(n1, n2)] * y)

        e_lat = model.NewIntVar(0, 10**9, f"elat_{edge.source_ms}_{edge.target_ms}")
        model.Add(e_lat == sum(lat_terms))
        edge_lat_vars[(edge.source_ms, edge.target_ms)] = e_lat

    # Shared-link bandwidth constraints: B_existing_l + B_candidate_l <= B_capacity_l
    for lid, link in sorted(snapshot.links.items()):
        if not link.available:
            model.Add(sum(link_terms[lid]) == 0)
        else:
            residual_scaled = max(0, int(round((link.bandwidth_capacity_mbps - link.offered_traffic_mbps) * scale_factor)))
            model.Add(sum(link_terms[lid]) <= residual_scaled)

    # Complete-chain SLO constraints with auxiliary variables for parallel branch synchronization
    margin_scaled = int(round(slo_safety_margin_ms * scale_factor))
    for wf_id, wf in sorted(dag.workflows.items()):
        stage_vars: List[cp_model.IntVar] = []
        prev_stage: List[str] = []
        for s_idx, stage in enumerate(wf.ordered_stages):
            ms_delay_vars: List[cp_model.IntVar] = []
            for ms_id in stage:
                proc_expr = sum(
                    int(round((dag.microservices[ms_id].base_processing_ms / snapshot.nodes[n].speed_factor) * scale_factor))
                    * x[(ms_id, n)]
                    for n in node_ids
                )
                if prev_stage:
                    comm_candidates = [
                        edge_lat_vars[(p, ms_id)]
                        for p in prev_stage
                        if (p, ms_id) in edge_lat_vars
                    ]
                    if comm_candidates:
                        comm_var = model.NewIntVar(0, 10**9, f"comm_{wf_id}_{s_idx}_{ms_id}")
                        model.AddMaxEquality(comm_var, comm_candidates)
                    else:
                        comm_var = model.NewConstant(0)
                else:
                    comm_var = model.NewConstant(0)

                d_var = model.NewIntVar(0, 10**9, f"delay_{wf_id}_{s_idx}_{ms_id}")
                model.Add(d_var == proc_expr + comm_var)
                ms_delay_vars.append(d_var)

            s_var = model.NewIntVar(0, 10**9, f"stage_{wf_id}_{s_idx}")
            model.AddMaxEquality(s_var, ms_delay_vars)
            stage_vars.append(s_var)
            prev_stage = stage

        slo_limit_scaled = int(round(wf.slo.slo_ms * scale_factor)) - margin_scaled
        model.Add(sum(stage_vars) <= max(0, slo_limit_scaled))

    return model, x, ms_ids, node_ids
